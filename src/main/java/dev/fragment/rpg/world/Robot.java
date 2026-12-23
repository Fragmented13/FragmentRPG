package dev.fragment.rpg.world;

import com.hypixel.hytale.protocol.Direction;
import com.hypixel.hytale.protocol.FormattedMessage;
import com.hypixel.hytale.protocol.InputActionTrigger;
import com.hypixel.hytale.protocol.MouseButtonEvent;
import com.hypixel.hytale.protocol.MouseButtonState;
import com.hypixel.hytale.protocol.MouseButtonType;
import com.hypixel.hytale.protocol.MovementStates;
import com.hypixel.hytale.protocol.NetworkChannel;
import com.hypixel.hytale.protocol.Position;
import com.hypixel.hytale.protocol.TeleportAck;
import com.hypixel.hytale.protocol.ToClientPacket;
import com.hypixel.hytale.protocol.ToServerPacket;
import com.hypixel.hytale.protocol.WorldInteraction;
import com.hypixel.hytale.protocol.CachedPacket;
import com.hypixel.hytale.protocol.io.ChannelConnection;
import com.hypixel.hytale.protocol.io.ConnectionHandler;
import com.hypixel.hytale.protocol.io.PacketStatsRecorder;
import com.hypixel.hytale.protocol.packets.camera.SetServerCamera;
import com.hypixel.hytale.protocol.packets.connection.QuicApplicationErrorCode;
import com.hypixel.hytale.protocol.packets.interface_.CustomHud;
import com.hypixel.hytale.protocol.packets.interface_.HudComponent;
import com.hypixel.hytale.protocol.packets.interface_.ResetUserInterfaceState;
import com.hypixel.hytale.protocol.packets.interface_.ServerMessage;
import com.hypixel.hytale.protocol.packets.interface_.UpdateVisibleHudComponents;
import com.hypixel.hytale.protocol.packets.player.ClientInputAction;
import com.hypixel.hytale.protocol.packets.player.ClientMovement;
import com.hypixel.hytale.protocol.packets.player.ClientReady;
import com.hypixel.hytale.protocol.packets.player.ClientTeleport;
import com.hypixel.hytale.protocol.packets.player.JoinWorld;
import com.hypixel.hytale.protocol.packets.player.MouseInteraction;
import com.hypixel.hytale.protocol.packets.setup.SetTimeDilation;
import com.hypixel.hytale.protocol.packets.world.ClearEditorTimeOverride;
import com.hypixel.hytale.protocol.packets.world.UpdateEditorTimeOverride;
import com.hypixel.hytale.server.core.auth.PlayerAuthentication;
import com.hypixel.hytale.server.core.io.ProtocolVersion;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.Universe;
import org.joml.Vector3d;

import java.lang.foreign.MemorySegment;
import java.net.InetSocketAddress;
import java.net.SocketAddress;
import java.security.cert.X509Certificate;
import java.time.Duration;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;
import java.util.function.BiConsumer;
import java.util.function.BiFunction;
import java.util.function.BooleanSupplier;
import java.util.logging.Level;

/**
 * A player with no client, for a boot in the PC's VM (JourneyCheck): it joins through the server's own door, answers what a client must
 * (ready for chunks, ready to play, every teleport) and moves by the client's own packets. What it is sent is counted and thrown
 * away. It proves what the server does with a player, and nothing of what one sees. Never made without JourneyCheck's property.
 */
final class Robot implements ChannelConnection {
    final UUID id;
    final String name;
    private final ScheduledExecutorService hands = Executors.newSingleThreadScheduledExecutor(r -> {
        Thread t = new Thread(r, "FragmentRPG robot");
        t.setDaemon(true);
        return t;
    });
    private volatile ConnectionHandler handler;
    private volatile boolean open = true;
    volatile PlayerRef ref;
    /** Where it stands and looks, as its client would have it. */
    final Vector3d at = new Vector3d();
    volatile float yaw;
    volatile String closed;
    /** Its client hangs in the loading picture: it never says that it is ready. */
    volatile boolean deaf;
    final Map<String, Integer> sent = new TreeMap<>();
    /** What its client shows: the server's camera, how fast time runs, an hour of its own, our screens, the game's own parts of the screen, the chat's last lines. */
    volatile boolean camera, hour;
    volatile float time = 1;
    final Set<String> screens = java.util.concurrent.ConcurrentHashMap.newKeySet();
    volatile Set<HudComponent> parts = Set.of();
    final java.util.concurrent.ConcurrentLinkedDeque<String> chat = new java.util.concurrent.ConcurrentLinkedDeque<>();

    Robot(UUID id, String name) {
        this.id = id;
        this.name = name;
    }

    CompletableFuture<PlayerRef> join() {
        return Universe.get().addPlayer(this, "en-US", new ProtocolVersion(0), new PlayerAuthentication(id, name), 6).thenApply(p -> {
            ref = p;
            return p;
        });
    }

    /** He quits as a client does: the line goes dead, and its handler closes: he is off the list of open connections and out of the universe. */
    void leave() {
        open = false;
        if (handler instanceof com.hypixel.hytale.server.core.io.PacketHandler h) h.closed(null);
        else if (ref != null) Universe.get().removePlayer(ref);
        hands.shutdown();
    }

    private void later(Runnable r, long ms) {
        try {
            hands.schedule(() -> {
                try {
                    r.run();
                } catch (RuntimeException e) {
                    Quiet.once("a robot's answer", e);
                }
            }, ms, TimeUnit.MILLISECONDS);
        } catch (java.util.concurrent.RejectedExecutionException ignored) {
            // it has left
        }
    }

    /** A packet as itself: some come cached, their bytes made already. */
    private static <T> T open(ToClientPacket p, Class<T> as, BiFunction<MemorySegment, Integer, T> read) {
        if (as.isInstance(p)) return as.cast(p);
        MemorySegment b = MemorySegment.ofArray(new byte[p.computeSize()]);
        p.serialize(b, 0);
        return read.apply(b, 0);
    }

    /** How many packets it was sent so far. */
    long packets() {
        synchronized (sent) {
            return sent.values().stream().mapToLong(Integer::longValue).sum();
        }
    }

    /** What the screen is like now. */
    private void sees(ToClientPacket p) {
        switch (p.getId()) {
            case SetServerCamera.PACKET_ID -> camera = open(p, SetServerCamera.class, SetServerCamera::toObject).isLocked;
            case SetTimeDilation.PACKET_ID -> time = open(p, SetTimeDilation.class, SetTimeDilation::toObject).timeDilation;
            case UpdateEditorTimeOverride.PACKET_ID -> hour = true;
            case ClearEditorTimeOverride.PACKET_ID -> hour = false;
            case ResetUserInterfaceState.PACKET_ID -> screens.clear();
            case CustomHud.PACKET_ID -> {
                CustomHud h = open(p, CustomHud.class, CustomHud::toObject);
                if (h.clear && (h.commands == null || h.commands.length == 0)) screens.remove(String.valueOf(h.hudId));
                else screens.add(String.valueOf(h.hudId));
            }
            case UpdateVisibleHudComponents.PACKET_ID -> {
                HudComponent[] all = open(p, UpdateVisibleHudComponents.class, UpdateVisibleHudComponents::toObject).visibleComponents;
                parts = all == null ? Set.of() : new java.util.TreeSet<>(java.util.Arrays.asList(all));
            }
            case ServerMessage.PACKET_ID -> {
                FormattedMessage m = open(p, ServerMessage.class, ServerMessage::toObject).message;
                chat.addLast(m == null ? "" : words(m));
                while (chat.size() > 300) chat.pollFirst();
            }
            default -> { }
        }
    }

    private static String words(FormattedMessage m) {
        StringBuilder b = new StringBuilder(m.rawText != null ? m.rawText : m.messageId != null ? "{" + m.messageId + "}" : "");
        if (m.children != null) for (FormattedMessage c : m.children) b.append(words(c));
        return b.toString();
    }

    private void take(ToClientPacket p) {
        try {
            sees(p);
        } catch (RuntimeException e) {
            Quiet.once("a robot's look at " + p.getClass().getSimpleName(), e);
        }
        synchronized (sent) {
            sent.merge(p instanceof CachedPacket<?> c ? c.getPacketType().getSimpleName() : p.getClass().getSimpleName(), 1, Integer::sum);
        }
        if (p.getId() == JoinWorld.PACKET_ID && !deaf) {                 // it comes cached, its bytes made already
            later(() -> handler.handle(new ClientReady(true, false)), 60);
            later(() -> handler.handle(new ClientReady(true, true)), 900);
        } else if (p.getId() == ClientTeleport.PACKET_ID) {
            ClientTeleport t = open(p, ClientTeleport.class, ClientTeleport::toObject);
            Position to = t.modelTransform == null ? null : t.modelTransform.position;
            later(() -> {
                synchronized (at) {
                    if (to != null) at.set(to.x, to.y, to.z);
                }
                move(new MovementStates(), new TeleportAck(t.teleportId));
            }, 30);
        }
    }

    /** Something its client sends. */
    void sends(ToServerPacket p) {
        ConnectionHandler h = handler;
        if (h != null && open) h.handle(p);
    }

    /** One of our keys, down and up again (FragmentRPG_Cell1 to 9, FragmentRPG_Use). */
    void presses(String action) {
        sends(new ClientInputAction(action, InputActionTrigger.Started));
        sends(new ClientInputAction(action, InputActionTrigger.Completed));
    }

    /** A click at a point of the screen (0 to 1 across and up), slot being the one in its hand. */
    void clicks(boolean left, float x, float y, int slot) {
        for (MouseButtonState s : new MouseButtonState[]{MouseButtonState.Pressed, MouseButtonState.Released}) {
            sends(new MouseInteraction(System.currentTimeMillis(), slot, null, new org.joml.Vector2f(x, y),
                    new MouseButtonEvent(left ? MouseButtonType.Left : MouseButtonType.Right, s, (byte) 1), null, new WorldInteraction(-1, null, null)));
        }
    }

    /** The client's movement packet: where it stands, how it looks, what its legs do. */
    void move(MovementStates legs, TeleportAck ack) {
        if (handler == null) return;
        ClientMovement m = new ClientMovement();
        legs.onGround = true;
        m.movementStates = legs;
        synchronized (at) {
            m.absolutePosition = new Position(at.x, at.y, at.z);
        }
        m.bodyOrientation = new Direction(yaw, 0f, 0f);
        m.lookOrientation = new Direction(yaw, 0f, 0f);
        m.teleportAck = ack;
        handler.handle(m);
    }

    @Override
    public void flush() { }

    @Override
    public void write(ToClientPacket p) {
        take(p);
    }

    @Override
    public void writeAndFlush(ToClientPacket p) {
        take(p);
    }

    @Override
    public void write(ToClientPacket[] all) {
        for (ToClientPacket p : all) take(p);
    }

    @Override
    public void writeAndFlush(ToClientPacket[] all) {
        for (ToClientPacket p : all) take(p);
    }

    @Override
    public boolean isActive() {
        return open;
    }

    @Override
    public boolean isWritable() {
        return open;
    }

    @Override
    public SocketAddress remoteAddress() {
        return new InetSocketAddress(java.net.InetAddress.getLoopbackAddress(), 1);
    }

    @Override
    public String formatRemoteAddress() {
        return "robot";
    }

    @Override
    public void disconnect(FormattedMessage why) {
        closed = "disconnected: " + (why == null ? "?" : why.messageId + " " + why.rawText);
        open = false;
    }

    @Override
    public PacketStatsRecorder getPacketStatsRecorder() {
        return PacketStatsRecorder.NOOP;
    }

    @Override
    public String getSniHostname() {
        return null;
    }

    @Override
    public boolean isFromSameOrigin(ChannelConnection other) {
        return other == this;
    }

    @Override
    public void execute(Runnable r) {
        later(r, 0);
    }

    @Override
    public X509Certificate getClientCertificate() {
        return null;
    }

    @Override
    public void initTimeoutContext(String a, String b) { }

    @Override
    public void updateTimeoutContext(String a, String b) { }

    @Override
    public void updateTimeoutContext(String a) { }

    @Override
    public void setPacketTimeout(Duration d) { }

    @Override
    public void clearPacketTimeout() { }

    @Override
    public void setStageTimeout(String stage, Duration d, BooleanSupplier done, Runnable late) { }

    @Override
    public void clearStageTimeout() { }

    @Override
    public void logConnectionTimings(String what, Level level) { }

    @Override
    public CompletableFuture<Void> setupAuxiliaryChannels(ConnectionHandler h, BiConsumer<NetworkChannel, ChannelConnection> set) {
        for (NetworkChannel c : NetworkChannel.values()) set.accept(c, this);
        return CompletableFuture.completedFuture(null);
    }

    @Override
    public void setChannelHandler(ConnectionHandler h) {
        ConnectionHandler old = handler;
        handler = h;
        if (old != null) old.unregistered(h);
        h.registered(old);
    }

    @Override
    public void closeConnection() {
        closeApplicationConnection();
    }

    @Override
    public void closeApplicationConnection() {
        closed = closed == null ? "closed" : closed;
        open = false;
    }

    @Override
    public void closeApplicationConnection(QuicApplicationErrorCode code) {
        closeApplicationConnection();
    }

    @Override
    public void closeApplicationConnection(QuicApplicationErrorCode code, FormattedMessage why) {
        closeApplicationConnection();
    }

    @Override
    public void updateStreamPriority(int a, boolean b) { }
}

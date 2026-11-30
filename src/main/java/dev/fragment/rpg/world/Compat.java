package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.plugin.PluginBase;
import com.hypixel.hytale.server.core.universe.world.World;

import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.util.concurrent.Executor;
import java.util.concurrent.TimeUnit;

/**
 * Running something on a world's thread a while later. 0.7.7 has World.scheduleAfter; the fishing plugin found that
 * 0.8's pre-releases drop it for the plugin's TaskRegistry, so both are reached by reflection (its Compat, cut down).
 */
final class Compat {
    private Compat() { }

    private static final Method SCHEDULE_AFTER = method(World.class, "scheduleAfter", Runnable.class, long.class, TimeUnit.class);
    private static volatile Object tasks;
    private static volatile Method schedule;

    static void init(PluginBase plugin) {
        try {
            tasks = plugin.getTaskRegistry();
        } catch (Throwable t) {
            Quiet.once("the task registry", t);
        }
    }

    static void after(World world, Runnable task, long delayMs) {
        try {
            if (SCHEDULE_AFTER != null) {
                SCHEDULE_AFTER.invoke(world, task, delayMs, TimeUnit.MILLISECONDS);
                return;
            }
            Method m = schedule;
            if (m == null) {
                m = method(tasks.getClass(), "schedule", Runnable.class, long.class, TimeUnit.class, Executor.class);
                schedule = m;
            }
            m.invoke(tasks, task, delayMs, TimeUnit.MILLISECONDS, world);
        } catch (InvocationTargetException e) {
            Quiet.once("scheduling", e.getCause());
        } catch (ReflectiveOperationException | RuntimeException e) {
            Quiet.once("scheduling", e);
        }
    }

    private static Method method(Class<?> owner, String name, Class<?>... args) {
        try {
            return owner.getMethod(name, args);
        } catch (NoSuchMethodException | SecurityException e) {
            return null;
        }
    }
}

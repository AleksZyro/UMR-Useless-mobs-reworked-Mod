package com.Momik.usless_mobs.ritual;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

/**
 * Offerings laid onto a ritual altar (moss / rooted dirt for the Living Warden, a brewing stand for the Witch Boss).
 * Each offering is a vanilla item display entity floating above the altar block, so it is visible to everyone,
 * saved with the world (it survives a restart) and needs no own renderer. The display carries the altar position,
 * the item and the player who laid it down; only that player can take it back. The nature crystal consumes the
 * offerings when the boss really appears.
 */
public final class RitualOfferings {
    public static final String ALTAR_KEY = "usless_mobs.OfferingAltar";
    public static final String OWNER_KEY = "usless_mobs.OfferingOwner";
    public static final String ITEM_KEY = "usless_mobs.OfferingItem";
    public static final String ORDER_KEY = "usless_mobs.OfferingOrder";

    private RitualOfferings() {}

    /** The offerings lying on {@code altar}, oldest first. */
    public static List<Display.ItemDisplay> at(ServerLevel level, BlockPos altar) {
        AABB box = new AABB(altar).inflate(1.0D, 2.0D, 1.0D);
        List<Display.ItemDisplay> list = new ArrayList<>(level.getEntitiesOfClass(Display.ItemDisplay.class, box,
                d -> d.isAlive() && d.getPersistentData().getLong(ALTAR_KEY) == altar.asLong()
                        && d.getPersistentData().contains(ITEM_KEY)));
        list.sort(Comparator.comparingLong(d -> d.getPersistentData().getLong(ORDER_KEY)));
        return list;
    }

    public static boolean has(ServerLevel level, BlockPos altar, Item item) {
        return at(level, altar).stream().anyMatch(d -> item(d).is(item));
    }

    public static ItemStack item(Display.ItemDisplay display) {
        return ItemStack.of(display.getPersistentData().getCompound(ITEM_KEY));
    }

    /**
     * Lays one {@code item} from {@code player}'s hand onto the altar at {@code slot} (a position above the block,
     * relative to its centre). Returns false if this kind of offering already lies there.
     */
    public static boolean lay(ServerLevel level, BlockPos altar, Player player, ItemStack held, Vec3 slot) {
        if (has(level, altar, held.getItem())) {
            return false;
        }
        Display.ItemDisplay display = EntityType.ITEM_DISPLAY.create(level);
        if (display == null) {
            return false;
        }
        ItemStack one = held.copyWithCount(1);
        Vec3 pos = Vec3.atBottomCenterOf(altar).add(slot);
        display.moveTo(pos.x, pos.y, pos.z, 0.0F, 0.0F);
        CompoundTag tag = display.saveWithoutId(new CompoundTag());
        tag.put("item", one.save(new CompoundTag()));
        tag.putString("billboard", "vertical");
        CompoundTag transformation = new CompoundTag();
        transformation.put("translation", floats(0.0F, 0.0F, 0.0F));
        transformation.put("left_rotation", floats(0.0F, 0.0F, 0.0F, 1.0F));
        transformation.put("scale", floats(0.45F, 0.45F, 0.45F));
        transformation.put("right_rotation", floats(0.0F, 0.0F, 0.0F, 1.0F));
        tag.put("transformation", transformation);
        display.load(tag);
        display.getPersistentData().putLong(ALTAR_KEY, altar.asLong());
        display.getPersistentData().putUUID(OWNER_KEY, player.getUUID());
        display.getPersistentData().put(ITEM_KEY, one.save(new CompoundTag()));
        display.getPersistentData().putLong(ORDER_KEY, level.getGameTime() * 16 + at(level, altar).size());
        if (!level.addFreshEntity(display)) {
            return false;
        }
        if (!player.getAbilities().instabuild) {
            held.shrink(1);
        }
        return true;
    }

    /** {@code player} takes back the newest offering they laid on this altar; null if there is none of theirs. */
    @Nullable
    public static ItemStack takeBack(ServerLevel level, BlockPos altar, Player player) {
        List<Display.ItemDisplay> list = at(level, altar);
        for (int i = list.size() - 1; i >= 0; i--) {
            Display.ItemDisplay display = list.get(i);
            CompoundTag data = display.getPersistentData();
            if (data.hasUUID(OWNER_KEY) && data.getUUID(OWNER_KEY).equals(player.getUUID())) {
                ItemStack stack = item(display);
                display.discard();
                if (!player.getInventory().add(stack.copy())) {
                    player.drop(stack.copy(), false);
                }
                return stack;
            }
        }
        return null;
    }

    /** All offerings of these kinds lie on the altar (in any order, laid by anyone). */
    public static boolean complete(ServerLevel level, BlockPos altar, Item... items) {
        for (Item item : items) {
            if (!has(level, altar, item)) {
                return false;
            }
        }
        return true;
    }

    /** Removes one offering of each kind; called only after the boss was added to the world. */
    public static void consume(ServerLevel level, BlockPos altar, Item... items) {
        List<Display.ItemDisplay> list = at(level, altar);
        for (Item item : items) {
            for (Display.ItemDisplay display : list) {
                if (display.isAlive() && item(display).is(item)) {
                    display.discard();
                    break;
                }
            }
        }
    }

    @Nullable
    public static UUID owner(Display.ItemDisplay display) {
        return display.getPersistentData().hasUUID(OWNER_KEY) ? display.getPersistentData().getUUID(OWNER_KEY) : null;
    }

    private static net.minecraft.nbt.ListTag floats(float... values) {
        net.minecraft.nbt.ListTag list = new net.minecraft.nbt.ListTag();
        for (float v : values) {
            list.add(net.minecraft.nbt.FloatTag.valueOf(v));
        }
        return list;
    }
}

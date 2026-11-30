package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.Usless_mobs;
import com.Momik.usless_mobs.repath.RepathContent;
import com.Momik.usless_mobs.repath.RepathPack;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientPacketListener;
import net.minecraft.client.server.IntegratedServer;
import net.minecraft.resources.ResourceLocation;

/**
 * Client view of "does this world have UMR Repath": the integrated server's pack selection in
 * singleplayer, otherwise whether the server sent the Repath recipes (they only exist inside the pack).
 * Used to hide Repath items from the creative tabs of worlds without Repath.
 */
public final class ClientRepathState {
    private ClientRepathState() {}

    public static boolean isEnabled() {
        Minecraft minecraft = Minecraft.getInstance();
        IntegratedServer server = minecraft.getSingleplayerServer();
        if (server != null) {
            return RepathPack.isEnabled(server);
        }
        ClientPacketListener connection = minecraft.getConnection();
        if (connection == null) {
            return false;
        }
        return connection.getRecipeManager().getRecipeIds().anyMatch(ClientRepathState::isRepathRecipe);
    }

    private static boolean isRepathRecipe(ResourceLocation id) {
        if (!Usless_mobs.MODID.equals(id.getNamespace())) {
            return false;
        }
        String path = id.getPath();
        String name = path.substring(path.lastIndexOf('/') + 1);
        return RepathContent.isRepath(ResourceLocation.tryBuild(Usless_mobs.MODID, name));
    }
}

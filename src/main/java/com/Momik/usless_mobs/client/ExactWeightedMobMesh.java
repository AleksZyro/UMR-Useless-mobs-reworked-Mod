package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.Usless_mobs;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.Resource;
import net.minecraft.server.packs.resources.ResourceManager;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.EOFException;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.List;

/** Loads and skins exact Tripo surfaces with deterministic four-weight vertices. */
final class ExactWeightedMobMesh {
    private static final byte[] MAGIC = new byte[]{'U', 'M', 'S', 'K', 'I', 'N', '1', 0};
    private static final int MAX_BONES = 64;
    private static final int MAX_INFLUENCES = 4;
    private static final int MAX_VERTICES = 2_000_000;
    private static final int MAX_TRIANGLES = 2_000_000;
    private static final int VERTEX_STRIDE = 5;

    private final ResourceLocation resource;
    private final String[] boneNames;
    private final int[] parents;
    private final float[] pivots;
    private final float[] vertices;
    private final byte[] boneIndices;
    private final float[] weights;
    private final int[] triangles;
    private final float[] restVertices;
    private final float[] skinnedVertices;
    private final RenderScratch scratch = new RenderScratch();

    private ExactWeightedMobMesh(ResourceLocation resource, String[] boneNames,
                                 int[] parents, float[] pivots, float[] vertices,
                                 byte[] boneIndices, float[] weights, int[] triangles) {
        this.resource = resource;
        this.boneNames = boneNames;
        this.parents = parents;
        this.pivots = pivots;
        this.vertices = vertices;
        this.boneIndices = boneIndices;
        this.weights = weights;
        this.triangles = triangles;
        int vertexCount = vertices.length / VERTEX_STRIDE;
        this.restVertices = new float[Math.multiplyExact(vertexCount, 3)];
        this.skinnedVertices = new float[this.restVertices.length];
        for (int vertex = 0; vertex < vertexCount; vertex++) {
            int sourceOffset = vertex * VERTEX_STRIDE;
            int positionOffset = vertex * 3;
            this.restVertices[positionOffset] = vertices[sourceOffset];
            this.restVertices[positionOffset + 1] = vertices[sourceOffset + 1];
            this.restVertices[positionOffset + 2] = vertices[sourceOffset + 2];
        }
    }

    static ExactWeightedMobMesh load(ResourceManager resourceManager, String mobName,
                                     List<String> expectedBones) throws IOException {
        ResourceLocation location = ResourceLocation.tryBuild(
                Usless_mobs.MODID, "meshes/entity/custom3d/weighted/" + mobName + ".skinmesh");
        if (location == null) {
            throw new IOException("Invalid weighted Tripo mesh resource name: " + mobName);
        }
        Resource resource = resourceManager.getResource(location)
                .orElseThrow(() -> new IOException("Missing weighted Tripo mesh resource: " + location));
        try (DataInputStream input = new DataInputStream(new BufferedInputStream(resource.open()))) {
            if (!Arrays.equals(input.readNBytes(MAGIC.length), MAGIC)) {
                throw new IOException("Invalid weighted Tripo mesh header: " + location);
            }
            int boneCount = readUnsignedShortLe(input);
            if (boneCount <= 0 || boneCount > MAX_BONES || boneCount != expectedBones.size()) {
                throw new IOException("Invalid weighted Tripo bone count: " + boneCount);
            }
            String[] boneNames = new String[boneCount];
            int[] parents = new int[boneCount];
            float[] pivots = new float[Math.multiplyExact(boneCount, 3)];
            for (int bone = 0; bone < boneCount; bone++) {
                int nameLength = readUnsignedShortLe(input);
                if (nameLength <= 0 || nameLength > 128) {
                    throw new IOException("Invalid weighted Tripo bone name length: " + nameLength);
                }
                byte[] nameBytes = input.readNBytes(nameLength);
                if (nameBytes.length != nameLength) {
                    throw new EOFException("Weighted Tripo bone name is truncated");
                }
                String name = new String(nameBytes, StandardCharsets.UTF_8);
                if (!name.equals(expectedBones.get(bone))) {
                    throw new IOException("Weighted Tripo bone order does not match its rig: " + name);
                }
                int parent = readSignedShortLe(input);
                if (parent < -1 || parent >= bone) {
                    throw new IOException("Invalid weighted Tripo parent for " + name + ": " + parent);
                }
                boneNames[bone] = name;
                parents[bone] = parent;
                int pivotOffset = bone * 3;
                pivots[pivotOffset] = readFiniteFloatLe(input) / 16F;
                pivots[pivotOffset + 1] = readFiniteFloatLe(input) / 16F;
                pivots[pivotOffset + 2] = readFiniteFloatLe(input) / 16F;
            }

            int vertexCount = readIntLe(input);
            if (vertexCount <= 0 || vertexCount > MAX_VERTICES) {
                throw new IOException("Invalid weighted Tripo vertex count: " + vertexCount);
            }
            float[] vertices = new float[Math.multiplyExact(vertexCount, VERTEX_STRIDE)];
            byte[] boneIndices = new byte[Math.multiplyExact(vertexCount, MAX_INFLUENCES)];
            float[] weights = new float[Math.multiplyExact(vertexCount, MAX_INFLUENCES)];
            for (int vertex = 0; vertex < vertexCount; vertex++) {
                int vertexOffset = vertex * VERTEX_STRIDE;
                vertices[vertexOffset] = readFiniteFloatLe(input) / 16F;
                vertices[vertexOffset + 1] = readFiniteFloatLe(input) / 16F;
                vertices[vertexOffset + 2] = readFiniteFloatLe(input) / 16F;
                vertices[vertexOffset + 3] = readFiniteFloatLe(input);
                vertices[vertexOffset + 4] = readFiniteFloatLe(input);
                int influenceOffset = vertex * MAX_INFLUENCES;
                for (int influence = 0; influence < MAX_INFLUENCES; influence++) {
                    int bone = input.readUnsignedByte();
                    if (bone >= boneCount) {
                        throw new IOException("Weighted Tripo vertex references unknown bone " + bone);
                    }
                    boneIndices[influenceOffset + influence] = (byte) bone;
                }
                float weightSum = 0.0F;
                for (int influence = 0; influence < MAX_INFLUENCES; influence++) {
                    float weight = readFiniteFloatLe(input);
                    if (weight < 0.0F) {
                        throw new IOException("Weighted Tripo vertex contains a negative weight");
                    }
                    weights[influenceOffset + influence] = weight;
                    weightSum += weight;
                }
                if (Math.abs(weightSum - 1.0F) > 0.0001F) {
                    throw new IOException("Weighted Tripo vertex weights are not normalized");
                }
            }

            int triangleCount = readIntLe(input);
            if (triangleCount <= 0 || triangleCount > MAX_TRIANGLES) {
                throw new IOException("Invalid weighted Tripo triangle count: " + triangleCount);
            }
            int[] triangles = new int[Math.multiplyExact(triangleCount, 3)];
            for (int index = 0; index < triangles.length; index++) {
                int vertex = readIntLe(input);
                if (vertex < 0 || vertex >= vertexCount) {
                    throw new IOException("Weighted Tripo triangle references unknown vertex " + vertex);
                }
                triangles[index] = vertex;
            }
            if (input.read() != -1) {
                throw new IOException("Weighted Tripo mesh contains trailing bytes: " + location);
            }
            return new ExactWeightedMobMesh(
                    location, boneNames, parents, pivots, vertices, boneIndices, weights, triangles);
        } catch (EOFException exception) {
            throw new IOException("Weighted Tripo mesh is truncated: " + location, exception);
        } catch (ArithmeticException exception) {
            throw new IOException("Weighted Tripo mesh count overflow: " + location, exception);
        }
    }

    int boneCount() {
        return this.boneNames.length;
    }

    String boneName(int bone) {
        return this.boneNames[bone];
    }

    int parent(int bone) {
        return this.parents[bone];
    }

    int boneIndex(String boneName) {
        for (int index = 0; index < this.boneNames.length; index++) {
            if (this.boneNames[index].equals(boneName)) {
                return index;
            }
        }
        return -1;
    }

    float pivotX(int bone) {
        return this.pivots[bone * 3];
    }

    float pivotY(int bone) {
        return this.pivots[bone * 3 + 1];
    }

    float pivotZ(int bone) {
        return this.pivots[bone * 3 + 2];
    }

    private static final class RenderScratch {
        private final Vector3f first = new Vector3f();
        private final Vector3f second = new Vector3f();
        private final Vector3f third = new Vector3f();
        private final Vector3f normal = new Vector3f();
        private final Vector3f edge = new Vector3f();
    }

    void render(PoseStack poseStack, VertexConsumer buffer, int packedLight, int packedOverlay,
                Matrix4f[] boneMatrices) {
        if (boneMatrices.length < this.boneNames.length) {
            throw new IllegalArgumentException("Weighted pose does not contain every mesh bone");
        }
        skinAllVertices(boneMatrices);
        renderPositions(poseStack, buffer, packedLight, packedOverlay, this.skinnedVertices);
    }

    void renderRestPose(PoseStack poseStack, VertexConsumer buffer,
                        int packedLight, int packedOverlay) {
        renderPositions(poseStack, buffer, packedLight, packedOverlay, this.restVertices);
    }

    private void renderPositions(PoseStack poseStack, VertexConsumer buffer,
                                 int packedLight, int packedOverlay, float[] positions) {
        Matrix4f entityPose = poseStack.last().pose();
        Matrix3f entityNormal = poseStack.last().normal();
        RenderScratch work = this.scratch;
        for (int triangle = 0; triangle < this.triangles.length; triangle += 3) {
            // Runtime Y is reflected relative to the GLB. Reverse winding once.
            int firstVertex = this.triangles[triangle];
            int secondVertex = this.triangles[triangle + 2];
            int thirdVertex = this.triangles[triangle + 1];
            readPosition(positions, firstVertex, work.first);
            readPosition(positions, secondVertex, work.second);
            readPosition(positions, thirdVertex, work.third);
            calculateFaceNormal(work.first, work.second, work.third, work.normal, work.edge);
            entityNormal.transform(work.normal);
            emitVertex(firstVertex, work.first, entityPose, work.normal,
                    buffer, packedLight, packedOverlay);
            emitVertex(secondVertex, work.second, entityPose, work.normal,
                    buffer, packedLight, packedOverlay);
            emitVertex(thirdVertex, work.third, entityPose, work.normal,
                    buffer, packedLight, packedOverlay);
            emitVertex(thirdVertex, work.third, entityPose, work.normal,
                    buffer, packedLight, packedOverlay);
        }
    }

    private void skinAllVertices(Matrix4f[] matrices) {
        int vertexCount = this.vertices.length / VERTEX_STRIDE;
        for (int vertex = 0; vertex < vertexCount; vertex++) {
            writeSkinnedVertex(vertex, matrices);
        }
    }

    private void writeSkinnedVertex(int vertex, Matrix4f[] matrices) {
        int vertexOffset = vertex * VERTEX_STRIDE;
        float sourceX = this.vertices[vertexOffset];
        float sourceY = this.vertices[vertexOffset + 1];
        float sourceZ = this.vertices[vertexOffset + 2];
        float resultX = 0.0F;
        float resultY = 0.0F;
        float resultZ = 0.0F;
        int influenceOffset = vertex * MAX_INFLUENCES;
        for (int influence = 0; influence < MAX_INFLUENCES; influence++) {
            float weight = this.weights[influenceOffset + influence];
            if (weight <= 0.0F) {
                continue;
            }
            int bone = Byte.toUnsignedInt(this.boneIndices[influenceOffset + influence]);
            Matrix4f matrix = matrices[bone];
            resultX += weight * (matrix.m00() * sourceX + matrix.m10() * sourceY
                    + matrix.m20() * sourceZ + matrix.m30());
            resultY += weight * (matrix.m01() * sourceX + matrix.m11() * sourceY
                    + matrix.m21() * sourceZ + matrix.m31());
            resultZ += weight * (matrix.m02() * sourceX + matrix.m12() * sourceY
                    + matrix.m22() * sourceZ + matrix.m32());
        }
        int outputOffset = vertex * 3;
        this.skinnedVertices[outputOffset] = resultX;
        this.skinnedVertices[outputOffset + 1] = resultY;
        this.skinnedVertices[outputOffset + 2] = resultZ;
    }

    private static void readPosition(float[] positions, int vertex, Vector3f output) {
        int offset = vertex * 3;
        output.set(positions[offset], positions[offset + 1], positions[offset + 2]);
    }

    private void emitVertex(int vertex, Vector3f modelPosition, Matrix4f pose,
                            Vector3f normal, VertexConsumer buffer,
                            int packedLight, int packedOverlay) {
        float x = pose.m00() * modelPosition.x() + pose.m10() * modelPosition.y()
                + pose.m20() * modelPosition.z() + pose.m30();
        float y = pose.m01() * modelPosition.x() + pose.m11() * modelPosition.y()
                + pose.m21() * modelPosition.z() + pose.m31();
        float z = pose.m02() * modelPosition.x() + pose.m12() * modelPosition.y()
                + pose.m22() * modelPosition.z() + pose.m32();
        int vertexOffset = vertex * VERTEX_STRIDE;
        buffer.vertex(x, y, z, 1F, 1F, 1F, 1F,
                this.vertices[vertexOffset + 3], this.vertices[vertexOffset + 4],
                packedOverlay, packedLight, normal.x(), normal.y(), normal.z());
    }

    private static void calculateFaceNormal(Vector3f first, Vector3f second, Vector3f third,
                                            Vector3f normal, Vector3f edge) {
        normal.set(second).sub(first);
        edge.set(third).sub(first);
        normal.cross(edge);
        if (normal.lengthSquared() < 1.0E-12F) {
            normal.set(0, 1, 0);
        } else {
            normal.normalize();
        }
    }

    private static int readIntLe(DataInputStream input) throws IOException {
        return Integer.reverseBytes(input.readInt());
    }

    private static int readUnsignedShortLe(DataInputStream input) throws IOException {
        return Short.toUnsignedInt(Short.reverseBytes(input.readShort()));
    }

    private static int readSignedShortLe(DataInputStream input) throws IOException {
        return Short.reverseBytes(input.readShort());
    }

    private static float readFiniteFloatLe(DataInputStream input) throws IOException {
        float value = Float.intBitsToFloat(readIntLe(input));
        if (!Float.isFinite(value)) {
            throw new IOException("Weighted Tripo mesh contains a non-finite value");
        }
        return value;
    }
}

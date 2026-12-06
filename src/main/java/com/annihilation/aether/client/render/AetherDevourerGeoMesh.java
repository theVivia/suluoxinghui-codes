package com.annihilation.aether.client.render;

import com.annihilation.Annihilation;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.render.VertexConsumer;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.resource.Resource;
import net.minecraft.util.Identifier;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import org.joml.Vector4f;

import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/**
 * 原生 Java 基岩版几何模型解析与四环分组烘焙器 —— 1:1 完整还原作者原版《以太吞噬者》
 * (assets/annihilation/geo/aether_devourer.geo.json：321 骨骼 / 373 立方体 / 74×74 逐面 UV / 592×592 贴图)。
 *
 * 按根骨骼 bone190 下的四大部件（aether 核心、circle0 内环、circle1 中环、circle2 外环）分别烘焙，
 * 渲染时即可保持四环同心精密结构并实现独立异速陀螺旋转与破盾停摆！
 */
public final class AetherDevourerGeoMesh {

    public static final Identifier GEO_ID = Annihilation.id("geo/aether_devourer.geo.json");
    private static final float CENTER_Y_OFFSET = 288.0f;
    private static final float MODEL_SCALE = 1.0f / 118.0f;

    public record Quad(
            float x0, float y0, float z0, float u0, float v0,
            float x1, float y1, float z1, float u1, float v1,
            float x2, float y2, float z2, float u2, float v2,
            float x3, float y3, float z3, float u3, float v3,
            float nx, float ny, float nz
    ) {
    }

    public final List<Quad> coreQuads = new ArrayList<>();
    public final List<Quad> circle0Quads = new ArrayList<>();
    public final List<Quad> circle1Quads = new ArrayList<>();
    public final List<Quad> circle2Quads = new ArrayList<>();

    private static volatile AetherDevourerGeoMesh INSTANCE;
    private static volatile boolean ATTEMPTED = false;

    public static AetherDevourerGeoMesh getOrLoad() {
        if (INSTANCE != null) {
            return INSTANCE;
        }
        if (ATTEMPTED) {
            return null;
        }
        ATTEMPTED = true;
        try {
            Optional<Resource> res = MinecraftClient.getInstance().getResourceManager().getResource(GEO_ID);
            if (res.isEmpty()) {
                Annihilation.LOGGER.error("Missing Aether Devourer geo model: {}", GEO_ID);
                return null;
            }
            try (InputStreamReader reader = new InputStreamReader(res.get().getInputStream(), StandardCharsets.UTF_8)) {
                JsonObject root = JsonParser.parseReader(reader).getAsJsonObject();
                AetherDevourerGeoMesh mesh = parse(root);
                INSTANCE = mesh;
                Annihilation.LOGGER.info("Loaded original Aether Devourer geo mesh: core={} c0={} c1={} c2={} quads",
                        mesh.coreQuads.size(), mesh.circle0Quads.size(), mesh.circle1Quads.size(), mesh.circle2Quads.size());
                return mesh;
            }
        } catch (Exception e) {
            Annihilation.LOGGER.error("Failed to load Aether Devourer geo model", e);
            return null;
        }
    }

    public static void renderQuads(List<Quad> quads, MatrixStack.Entry entry, VertexConsumer vc,
                                   int light, int overlay, int argbColor) {
        int a = (argbColor >>> 24) & 0xFF;
        int r = (argbColor >>> 16) & 0xFF;
        int g = (argbColor >>> 8) & 0xFF;
        int b = argbColor & 0xFF;

        for (int i = 0, n = quads.size(); i < n; i++) {
            Quad q = quads.get(i);
            vc.vertex(entry, q.x0, q.y0, q.z0).color(r, g, b, a).texture(q.u0, q.v0).overlay(overlay).light(light).normal(entry, q.nx, q.ny, q.nz);
            vc.vertex(entry, q.x1, q.y1, q.z1).color(r, g, b, a).texture(q.u1, q.v1).overlay(overlay).light(light).normal(entry, q.nx, q.ny, q.nz);
            vc.vertex(entry, q.x2, q.y2, q.z2).color(r, g, b, a).texture(q.u2, q.v2).overlay(overlay).light(light).normal(entry, q.nx, q.ny, q.nz);
            vc.vertex(entry, q.x3, q.y3, q.z3).color(r, g, b, a).texture(q.u3, q.v3).overlay(overlay).light(light).normal(entry, q.nx, q.ny, q.nz);
        }
    }

    private static AetherDevourerGeoMesh parse(JsonObject root) {
        AetherDevourerGeoMesh mesh = new AetherDevourerGeoMesh();
        JsonObject geo = root.getAsJsonArray("minecraft:geometry").get(0).getAsJsonObject();
        JsonObject desc = geo.getAsJsonObject("description");
        float texW = desc.has("texture_width") ? desc.get("texture_width").getAsFloat() : 74.0f;
        float texH = desc.has("texture_height") ? desc.get("texture_height").getAsFloat() : 74.0f;

        JsonArray bonesArr = geo.getAsJsonArray("bones");
        Map<String, JsonObject> boneMap = new HashMap<>();
        List<JsonObject> boneList = new ArrayList<>();
        for (JsonElement el : bonesArr) {
            JsonObject b = el.getAsJsonObject();
            boneMap.put(b.get("name").getAsString(), b);
            boneList.add(b);
        }

        Map<String, Matrix4f> worldMatrices = new HashMap<>();
        for (JsonObject b : boneList) {
            String name = b.get("name").getAsString();
            Matrix4f worldMat = resolveBoneMatrix(name, boneMap, worldMatrices);
            if (!b.has("cubes")) {
                continue;
            }
            List<Quad> target = resolveGroupList(name, boneMap, mesh);
            JsonArray cubes = b.getAsJsonArray("cubes");
            for (JsonElement ce : cubes) {
                JsonObject c = ce.getAsJsonObject();
                bakeCube(c, worldMat, texW, texH, target);
            }
        }
        return mesh;
    }

    private static List<Quad> resolveGroupList(String boneName, Map<String, JsonObject> boneMap, AetherDevourerGeoMesh mesh) {
        String cur = boneName;
        for (int guard = 0; guard < 64 && cur != null; guard++) {
            if ("aether".equals(cur)) return mesh.coreQuads;
            if ("circle0".equals(cur)) return mesh.circle0Quads;
            if ("circle1".equals(cur)) return mesh.circle1Quads;
            if ("circle2".equals(cur)) return mesh.circle2Quads;
            JsonObject obj = boneMap.get(cur);
            cur = (obj != null && obj.has("parent")) ? obj.get("parent").getAsString() : null;
        }
        return mesh.coreQuads;
    }

    private static Matrix4f resolveBoneMatrix(String name, Map<String, JsonObject> boneMap, Map<String, Matrix4f> cache) {
        Matrix4f cached = cache.get(name);
        if (cached != null) {
            return cached;
        }
        JsonObject b = boneMap.get(name);
        if (b == null) {
            return new Matrix4f();
        }
        Matrix4f parentMat = b.has("parent")
                ? resolveBoneMatrix(b.get("parent").getAsString(), boneMap, cache)
                : new Matrix4f();

        Matrix4f local = pivotRotationMatrix(readVec3(b, "pivot"), readVec3(b, "rotation"));
        Matrix4f combined = new Matrix4f(parentMat).mul(local);
        cache.put(name, combined);
        return combined;
    }

    private static Matrix4f pivotRotationMatrix(float[] pivot, float[] rotDeg) {
        Matrix4f m = new Matrix4f();
        if (rotDeg[0] == 0.0f && rotDeg[1] == 0.0f && rotDeg[2] == 0.0f) {
            return m;
        }
        // 已在几何校验中证明：基岩版 ZYX 欧拉角按 (-rx, +ry, -rz) 围绕 pivot 旋转可使四大环严格同心汇聚于 (0, 288, 0)
        m.translate(pivot[0], pivot[1], pivot[2]);
        if (rotDeg[2] != 0.0f) m.rotateZ((float) Math.toRadians(-rotDeg[2]));
        if (rotDeg[1] != 0.0f) m.rotateY((float) Math.toRadians(rotDeg[1]));
        if (rotDeg[0] != 0.0f) m.rotateX((float) Math.toRadians(-rotDeg[0]));
        m.translate(-pivot[0], -pivot[1], -pivot[2]);
        return m;
    }

    private static void bakeCube(JsonObject c, Matrix4f boneMat, float texW, float texH, List<Quad> out) {
        float[] origin = readVec3(c, "origin");
        float[] size = readVec3(c, "size");
        Matrix4f cubeMat = new Matrix4f(boneMat);
        if (c.has("rotation")) {
            float[] cp = c.has("pivot") ? readVec3(c, "pivot")
                    : new float[]{origin[0] + size[0] * 0.5f, origin[1] + size[1] * 0.5f, origin[2] + size[2] * 0.5f};
            cubeMat.mul(pivotRotationMatrix(cp, readVec3(c, "rotation")));
        }

        float x0 = origin[0], y0 = origin[1], z0 = origin[2];
        float x1 = x0 + size[0], y1 = y0 + size[1], z1 = z0 + size[2];

        Vector3f p000 = xform(cubeMat, x0, y0, z0);
        Vector3f p100 = xform(cubeMat, x1, y0, z0);
        Vector3f p110 = xform(cubeMat, x1, y1, z0);
        Vector3f p010 = xform(cubeMat, x0, y1, z0);
        Vector3f p001 = xform(cubeMat, x0, y0, z1);
        Vector3f p101 = xform(cubeMat, x1, y0, z1);
        Vector3f p111 = xform(cubeMat, x1, y1, z1);
        Vector3f p011 = xform(cubeMat, x0, y1, z1);

        JsonObject uvObj = c.has("uv") && c.get("uv").isJsonObject() ? c.getAsJsonObject("uv") : null;
        if (uvObj == null) {
            return;
        }
        addFace(uvObj, "north", p010, p110, p100, p000, texW, texH, out);
        addFace(uvObj, "south", p111, p011, p001, p101, texW, texH, out);
        addFace(uvObj, "east",  p110, p111, p101, p100, texW, texH, out);
        addFace(uvObj, "west",  p011, p010, p000, p001, texW, texH, out);
        addFace(uvObj, "up",    p011, p111, p110, p010, texW, texH, out);
        addFace(uvObj, "down",  p000, p100, p101, p001, texW, texH, out);
    }

    private static void addFace(JsonObject uvObj, String face,
                                Vector3f a, Vector3f b, Vector3f c, Vector3f d,
                                float texW, float texH, List<Quad> out) {
        if (!uvObj.has(face)) {
            return;
        }
        JsonObject f = uvObj.getAsJsonObject(face);
        JsonArray uv = f.getAsJsonArray("uv");
        JsonArray sz = f.getAsJsonArray("uv_size");
        float u0 = uv.get(0).getAsFloat() / texW;
        float v0 = uv.get(1).getAsFloat() / texH;
        float u1 = (uv.get(0).getAsFloat() + sz.get(0).getAsFloat()) / texW;
        float v1 = (uv.get(1).getAsFloat() + sz.get(1).getAsFloat()) / texH;

        Vector3f e1 = new Vector3f(b).sub(a);
        Vector3f e2 = new Vector3f(c).sub(a);
        Vector3f n = e1.cross(e2);
        if (n.lengthSquared() > 1e-8f) {
            n.normalize();
        } else {
            n.set(0.0f, 1.0f, 0.0f);
        }

        out.add(new Quad(
                a.x, a.y, a.z, u0, v0,
                b.x, b.y, b.z, u1, v0,
                c.x, c.y, c.z, u1, v1,
                d.x, d.y, d.z, u0, v1,
                n.x, n.y, n.z
        ));
    }

    private static Vector3f xform(Matrix4f mat, float x, float y, float z) {
        Vector4f v = new Vector4f(x, y, z, 1.0f);
        mat.transform(v);
        return new Vector3f(
                v.x * MODEL_SCALE,
                (v.y - CENTER_Y_OFFSET) * MODEL_SCALE,
                v.z * MODEL_SCALE
        );
    }

    private static float[] readVec3(JsonObject obj, String key) {
        if (!obj.has(key)) {
            return new float[]{0.0f, 0.0f, 0.0f};
        }
        JsonArray arr = obj.getAsJsonArray(key);
        return new float[]{
                arr.get(0).getAsFloat(),
                arr.get(1).getAsFloat(),
                arr.get(2).getAsFloat()
        };
    }

    private AetherDevourerGeoMesh() {
    }
}

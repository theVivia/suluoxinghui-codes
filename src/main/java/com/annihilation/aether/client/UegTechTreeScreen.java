package com.annihilation.aether.client;

import com.annihilation.Annihilation;
import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.registry.AetherSounds;
import com.annihilation.aether.research.ClientResearchCache;
import com.annihilation.client.ui.UegPrimitives;
import com.annihilation.client.ui.UegTheme;
import com.annihilation.mixin.client.ClientAdvancementManagerAccessor;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.minecraft.advancement.AdvancementEntry;
import net.minecraft.advancement.AdvancementProgress;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.sound.PositionedSoundInstance;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.registry.Registries;
import net.minecraft.text.OrderedText;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;
import net.minecraft.util.Util;
import org.jetbrains.annotations.Nullable;
import org.lwjgl.glfw.GLFW;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * UEG 独立交互式全景科技树界面（v5.8）：
 * - 直接读取 assets/annihilation/ui/tech_tree.json（与离线网页版同源，涵盖 E0~E6 共 52 节点）
 * - 支持全屏自由拖拽平移、滚轮缩放、4 大轨道筛选、E0~E6 时代一键定位
 * - 实时同步 ClientResearchCache 破译时代与 11 平等元素掩码
 * - 右侧固定详情检查器：前置/后续节点一键跳转、工艺预览、一键跳转随身终端 [查配方 / 跳终端]
 */
public class UegTechTreeScreen extends Screen {

    private static final UegTheme THEME = UegTheme.E2_ELECTRIC;
    private static final int TOP_BAR_H = 28;
    private static final int BOT_BAR_H = 22;

    // 节点逻辑坐标网格参数（世界像素）
    private static final float COL_W = 136.0f;
    private static final float ROW_H = 52.0f;
    private static final float PAD_X = 28.0f;
    private static final float PAD_Y = 34.0f;
    private static final float NODE_W = 114.0f;
    private static final float NODE_H = 36.0f;

    private record EraInfo(int era, String code, String name, String subtitle, int color) {
    }

    private record TrackInfo(String id, String shortName, String name, int color) {
    }

    private record RecipePreview(String kind, List<String> inputs, String output) {
    }

    private record TechNode(
            String id,
            String advancementId,
            int era,
            String track,
            float col,
            float row,
            String frame,
            String title,
            String description,
            String unlockHint,
            String iconId,
            List<String> parents,
            List<String> chains,
            List<RecipePreview> recipes
    ) {
        float worldX() {
            return PAD_X + col * COL_W;
        }

        float worldY() {
            return PAD_Y + row * ROW_H;
        }
    }

    private record ClickBox(int x, int y, int w, int h, String payload) {
        boolean hit(int mx, int my) {
            return mx >= x && mx < x + w && my >= y && my < y + h;
        }
    }

    private static final class TreeData {
        final List<EraInfo> eras = new ArrayList<>();
        final List<TrackInfo> tracks = new ArrayList<>();
        final Map<String, TrackInfo> trackMap = new HashMap<>();
        final List<TechNode> nodes = new ArrayList<>();
        final Map<String, TechNode> nodeMap = new LinkedHashMap<>();
        final Map<String, List<String>> childrenMap = new HashMap<>();
    }

    private static volatile @Nullable TreeData cachedData = null;
    /** 无对应原版成就的辅助节点：本存档一旦达成（持有过核心物/推进过子项）即粘性保持已达成，消耗材料不再回退。 */
    private static final java.util.Set<String> STICKY_ACHIEVED_NODES = java.util.Collections.synchronizedSet(new java.util.HashSet<>());
    private static volatile int stickyWorldIdentity = 0;

    private final @Nullable Screen parent;
    private TreeData data;
    private long openMs;

    // 视图状态
    private float panX = 18.0f;
    private float panY = 14.0f;
    private float zoom = 0.88f;
    private boolean dragging = false;
    private double dragLastX;
    private double dragLastY;
    private boolean didDragMove = false;

    // 交互状态
    private String activeTrack = "all";
    private String selectedNodeId = "root";
    private @Nullable String hoveredNodeId = null;
    private long lastClickMs = 0L;
    private @Nullable String lastClickNodeId = null;
    private int inspectorScroll = 0;

    // 缓存点击区域（每帧渲染时重建，确保点击判定与绘制 100% 像素一致）
    private final List<ClickBox> trackBoxes = new ArrayList<>();
    private final List<ClickBox> eraBoxes = new ArrayList<>();
    private final List<ClickBox> linkBoxes = new ArrayList<>();
    private final List<ClickBox> elementBoxes = new ArrayList<>();
    private @Nullable ClickBox resetViewBox;
    private @Nullable ClickBox terminalBox;
    private @Nullable ClickBox closeBox;
    private @Nullable ClickBox inspectRecipeBox;
    private @Nullable ClickBox focusNodeBox;

    // 图标缓存
    private final Map<String, ItemStack> iconCache = new HashMap<>();

    public UegTechTreeScreen(@Nullable Screen parent) {
        this(parent, "root");
    }

    public UegTechTreeScreen(@Nullable Screen parent, @Nullable String initialNodeId) {
        super(Text.literal("湮灭：以太纪元 · 全景科技树"));
        this.parent = parent;
        if (initialNodeId != null && !initialNodeId.isEmpty()) {
            this.selectedNodeId = initialNodeId;
        }
    }

    private static TreeData loadTreeData() {
        TreeData existing = cachedData;
        if (existing != null) {
            return existing;
        }
        TreeData td = new TreeData();
        InputStream stream = null;
        try {
            MinecraftClient mc = MinecraftClient.getInstance();
            if (mc != null && mc.getResourceManager() != null) {
                var resOpt = mc.getResourceManager().getResource(Identifier.of(Annihilation.MOD_ID, "ui/tech_tree.json"));
                if (resOpt.isPresent()) {
                    stream = resOpt.get().getInputStream();
                }
            }
            if (stream == null) {
                stream = UegTechTreeScreen.class.getResourceAsStream("/assets/annihilation/ui/tech_tree.json");
            }
            if (stream != null) {
                try (InputStreamReader reader = new InputStreamReader(stream, StandardCharsets.UTF_8)) {
                    JsonObject root = JsonParser.parseReader(reader).getAsJsonObject();
                    if (root.has("eras")) {
                        for (JsonElement el : root.getAsJsonArray("eras")) {
                            JsonObject o = el.getAsJsonObject();
                            td.eras.add(new EraInfo(
                                    o.get("era").getAsInt(),
                                    getStr(o, "code", "E0"),
                                    getStr(o, "name", ""),
                                    getStr(o, "subtitle", ""),
                                    parseHexColor(getStr(o, "color", "#38D4F8"), 0xFF38D4F8)
                            ));
                        }
                    }
                    if (root.has("tracks")) {
                        for (JsonElement el : root.getAsJsonArray("tracks")) {
                            JsonObject o = el.getAsJsonObject();
                            String id = getStr(o, "id", "industry");
                            String shortName = switch (id) {
                                case "industry" -> "工业";
                                case "energy" -> "能源";
                                case "element" -> "元素";
                                case "explore" -> "探索";
                                default -> id;
                            };
                            TrackInfo ti = new TrackInfo(
                                    id,
                                    shortName,
                                    getStr(o, "name", shortName),
                                    parseHexColor(getStr(o, "color", "#38D4F8"), 0xFF38D4F8)
                            );
                            td.tracks.add(ti);
                            td.trackMap.put(id, ti);
                        }
                    }
                    if (root.has("nodes")) {
                        for (JsonElement el : root.getAsJsonArray("nodes")) {
                            JsonObject o = el.getAsJsonObject();
                            List<String> parents = new ArrayList<>();
                            if (o.has("parents")) {
                                for (JsonElement p : o.getAsJsonArray("parents")) {
                                    parents.add(p.getAsString());
                                }
                            }
                            List<RecipePreview> recipes = new ArrayList<>();
                            if (o.has("recipes")) {
                                for (JsonElement rEl : o.getAsJsonArray("recipes")) {
                                    JsonObject ro = rEl.getAsJsonObject();
                                    List<String> ins = new ArrayList<>();
                                    if (ro.has("inputs")) {
                                        for (JsonElement in : ro.getAsJsonArray("inputs")) {
                                            ins.add(in.getAsString());
                                        }
                                    }
                                    recipes.add(new RecipePreview(
                                            getStr(ro, "kind", "合成"),
                                            ins,
                                            getStr(ro, "output", "")
                                    ));
                                }
                            }
                            List<String> chains = new ArrayList<>();
                            if (o.has("chains")) {
                                for (JsonElement cEl : o.getAsJsonArray("chains")) {
                                    chains.add(cEl.getAsString());
                                }
                            }
                            TechNode node = new TechNode(
                                    getStr(o, "id", "node"),
                                    getStr(o, "advancementId", ""),
                                    o.has("era") ? o.get("era").getAsInt() : 0,
                                    getStr(o, "track", "industry"),
                                    o.has("col") ? o.get("col").getAsFloat() : 0.0f,
                                    o.has("row") ? o.get("row").getAsFloat() : 0.0f,
                                    getStr(o, "frame", "task"),
                                    getStr(o, "title", ""),
                                    getStr(o, "description", ""),
                                    getStr(o, "unlockHint", ""),
                                    getStr(o, "icon", "annihilation:steel_casing"),
                                    parents,
                                    chains,
                                    recipes
                            );
                            td.nodes.add(node);
                            td.nodeMap.put(node.id(), node);
                            td.childrenMap.put(node.id(), new ArrayList<>());
                        }
                    }
                    for (TechNode n : td.nodes) {
                        for (String p : n.parents()) {
                            List<String> list = td.childrenMap.get(p);
                            if (list != null) {
                                list.add(n.id());
                            }
                        }
                    }
                }
            }
        } catch (Exception e) {
            Annihilation.LOGGER.warn("Failed to load ui/tech_tree.json: {}", e.getMessage());
        }
        cachedData = td;
        return td;
    }

    private static String getStr(JsonObject o, String key, String def) {
        return o.has(key) && !o.get(key).isJsonNull() ? o.get(key).getAsString() : def;
    }

    private static int parseHexColor(String hex, int fallback) {
        if (hex == null) return fallback;
        String s = hex.trim();
        if (s.startsWith("#")) s = s.substring(1);
        try {
            if (s.length() == 6) {
                return 0xFF000000 | Integer.parseInt(s, 16);
            }
        } catch (NumberFormatException ignored) {
        }
        return fallback;
    }

    private ItemStack resolveIcon(String iconId) {
        return iconCache.computeIfAbsent(iconId, id -> {
            Identifier parsed = Identifier.tryParse(id);
            if (parsed != null && Registries.ITEM.containsId(parsed)) {
                Item item = Registries.ITEM.get(parsed);
                if (item != Items.AIR) {
                    return new ItemStack(item);
                }
            }
            Annihilation.LOGGER.warn("[TechTree] Unknown icon id '{}', falling back to data_research_terminal", id);
            Item fallback = Registries.ITEM.get(Annihilation.id("data_research_terminal"));
            return new ItemStack(fallback != Items.AIR ? fallback : Items.BOOK);
        });
    }

    private int drawerWidth() {
        return Math.max(126, Math.min(196, Math.round(this.width * 0.34f)));
    }

    private int canvasWidth() {
        return Math.max(110, this.width - drawerWidth());
    }

    private int canvasHeight() {
        return Math.max(80, this.height - TOP_BAR_H - BOT_BAR_H);
    }

    @Override
    protected void init() {
        super.init();
        this.openMs = Util.getMeasuringTimeMs();
        this.data = loadTreeData();
        playSound(AetherSounds.UI_OPEN_BOOT, 0.45f, 1.06f);
        if (!data.nodeMap.containsKey(selectedNodeId) && !data.nodes.isEmpty()) {
            selectedNodeId = data.nodes.get(0).id();
        }
        TechNode selNode = data.nodeMap.get(selectedNodeId);
        if (selNode != null && nodeVisibility(selNode) == 0) {
            selectedNodeId = data.nodeMap.containsKey("e0_terminal") ? "e0_terminal" : data.nodes.get(0).id();
        }
        centerOnEra(Math.min(6, ClientResearchCache.getMaxUnlockedEra()));
    }

    /**
     * 战争迷雾可见度（仅生存模式生效；创造模式全可见）：
     * - 2：完全可见（已完成，或当前已破译纪元中前置已达成的可推进目标）
     * - 1：前沿未知信号轮廓（前置已完成但尚未破译该纪元，仅显示 ???，不剧透图标/名称/配方）
     * - 0：完全隐藏（未探索到的深层科技与未来纪元，不在画布与检查器中出现）
     */
    private int nodeVisibility(TechNode node) {
        if (node == null) return 0;
        if (ClientResearchCache.isCreativeBypass()) return 2;
        int st = nodeState(node);
        if (st == 2) return 2;
        int curEra = ClientResearchCache.getMaxUnlockedEra();
        boolean rootOrParentDone = node.parents().isEmpty();
        if (!rootOrParentDone) {
            for (String pid : node.parents()) {
                TechNode pn = data.nodeMap.get(pid);
                if (pn != null && nodeState(pn) == 2) {
                    rootOrParentDone = true;
                    break;
                }
            }
        }
        if (st == 1 && rootOrParentDone && node.era() <= curEra) {
            return 2;
        }
        if (rootOrParentDone && node.era() <= curEra + 1) {
            return 1;
        }
        return 0;
    }

    private void centerOnEra(int era) {
        float minX = Float.MAX_VALUE;
        for (TechNode n : data.nodes) {
            if (n.era() == era) {
                minX = Math.min(minX, n.worldX());
            }
        }
        if (minX == Float.MAX_VALUE) {
            minX = PAD_X;
        }
        this.zoom = Math.max(0.68f, Math.min(0.96f, canvasWidth() / 560.0f));
        this.panX = 24.0f - (minX - 12.0f) * zoom;
        this.panY = 12.0f;
    }

    private void centerOnNode(TechNode n) {
        this.panX = canvasWidth() * 0.48f - (n.worldX() + NODE_W * 0.5f) * zoom;
        this.panY = canvasHeight() * 0.48f - (n.worldY() + NODE_H * 0.5f) * zoom;
    }

    /** 0 = 锁定, 1 = 当前时代目标, 2 = 已破译/已完成 */
    private int nodeState(TechNode node) {
        if (ClientResearchCache.isCreativeBypass()) {
            return 2;
        }
        // 切换存档/重连时清理无成就辅助节点的粘性缓存
        if (this.client != null && this.client.world != null) {
            int wid = System.identityHashCode(this.client.world);
            if (wid != stickyWorldIdentity) {
                stickyWorldIdentity = wid;
                STICKY_ACHIEVED_NODES.clear();
            }
        }
        if (isNodeCompletedRecursive(node, new java.util.HashSet<>())) {
            return 2;
        }
        int curEra = ClientResearchCache.getMaxUnlockedEra();
        if (node.era() <= curEra) {
            return 1;
        }
        // 若该节点的所有前置父节点均已完成，也标记为当前可推进目标
        if (!node.parents().isEmpty()) {
            boolean allParentsDone = true;
            for (String pid : node.parents()) {
                TechNode p = data.nodeMap.get(pid);
                if (p == null || !isNodeCompletedRecursive(p, new java.util.HashSet<>())) {
                    allParentsDone = false;
                    break;
                }
            }
            if (allParentsDone) {
                return 1;
            }
        }
        return 0;
    }

    private boolean isNodeCompletedRecursive(TechNode node, java.util.Set<String> visiting) {
        if (node == null || !visiting.add(node.id())) {
            return false;
        }
        if (isNodeDirectlyCompleted(node)) {
            return true;
        }
        // 任意后续子节点已完成，说明本前置节点必然早已推进完成（材料消耗后绝不倒退）
        List<String> children = data.childrenMap.getOrDefault(node.id(), List.of());
        for (String cid : children) {
            TechNode child = data.nodeMap.get(cid);
            if (child != null && isNodeCompletedRecursive(child, visiting)) {
                STICKY_ACHIEVED_NODES.add(node.id());
                return true;
            }
        }
        return false;
    }

    private boolean isNodeDirectlyCompleted(TechNode node) {
        if (STICKY_ACHIEVED_NODES.contains(node.id())) {
            return true;
        }
        // 1) 优先读取 Minecraft 原版持久化成就进度（服务端存档永久保存，消耗材料绝不丢失）
        if (isAdvancementDone(node.advancementId())) {
            STICKY_ACHIEVED_NODES.add(node.id());
            return true;
        }
        // 2) 依据世界级算力破译时代永久判定（跨时代或 E0/E1 基础节点已破译）
        int curEra = ClientResearchCache.getMaxUnlockedEra();
        if (node.era() < curEra || (curEra >= 6 && node.era() <= 6)) {
            return true;
        }
        if (curEra >= 1 && "e0_terminal".equals(node.id())) {
            return true;
        }
        if ("cat_upgrades".equals(node.id()) && (curEra >= 2
                || hasItemInInventory("annihilation:compute_module_t1")
                || hasItemInInventory("annihilation:compute_module_t2")
                || hasItemInInventory("annihilation:compute_module_t3")
                || hasItemInInventory("annihilation:compute_module_t4"))) {
            STICKY_ACHIEVED_NODES.add(node.id());
            return true;
        }
        // 3) 背包检测仅作正向点亮触发并立即粘性记住，消耗后不再回退
        if (hasItemInInventory(node.iconId())) {
            STICKY_ACHIEVED_NODES.add(node.id());
            return true;
        }
        return false;
    }

    private boolean isAdvancementDone(@Nullable String advancementId) {
        if (advancementId == null || advancementId.isEmpty()
                || this.client == null || this.client.player == null
                || this.client.player.networkHandler == null) {
            return false;
        }
        Identifier targetId = Identifier.tryParse(advancementId);
        if (targetId == null) {
            return false;
        }
        var handler = this.client.player.networkHandler.getAdvancementHandler();
        if (!(handler instanceof ClientAdvancementManagerAccessor accessor)) {
            return false;
        }
        Map<AdvancementEntry, AdvancementProgress> progresses = accessor.annihilation$getAdvancementProgresses();
        if (progresses == null) {
            return false;
        }
        for (Map.Entry<AdvancementEntry, AdvancementProgress> entry : progresses.entrySet()) {
            if (targetId.equals(entry.getKey().id())) {
                return entry.getValue() != null && entry.getValue().isDone();
            }
        }
        return false;
    }

    private boolean hasItemInInventory(String iconId) {
        if (this.client == null || this.client.player == null) return false;
        Identifier id = Identifier.tryParse(iconId);
        if (id == null || !Registries.ITEM.containsId(id)) return false;
        Item target = Registries.ITEM.get(id);
        var inv = this.client.player.getInventory();
        for (int i = 0; i < inv.size(); i++) {
            ItemStack st = inv.getStack(i);
            if (!st.isEmpty() && st.isOf(target)) {
                return true;
            }
        }
        return false;
    }

    @Override
    public void close() {
        playSound(AetherSounds.UI_CLOSE_SHUT, 0.35f, 1.0f);
        if (this.client != null) {
            this.client.setScreen(this.parent);
        }
    }

    @Override
    public boolean shouldPause() {
        return false;
    }

    @Override
    public void renderBackground(DrawContext context, int mouseX, int mouseY, float delta) {
        // 自定义全屏深空渲染，屏蔽原版模糊遮罩
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        long elapsed = Util.getMeasuringTimeMs() - openMs;
        context.fill(0, 0, this.width, this.height, 0xF2060B14);

        trackBoxes.clear();
        eraBoxes.clear();
        linkBoxes.clear();
        elementBoxes.clear();
        hoveredNodeId = null;

        renderCanvas(context, mouseX, mouseY, elapsed);
        renderInspector(context, mouseX, mouseY, elapsed);
        renderTopBar(context, mouseX, mouseY, elapsed);
        renderBottomBar(context, mouseX, mouseY);

        // 悬停节点浮窗速览（仅当鼠标在画布区且悬停到节点时；未探索前沿仅显示 ???）
        if (hoveredNodeId != null && mouseX < canvasWidth() && mouseY > TOP_BAR_H && mouseY < this.height - BOT_BAR_H) {
            TechNode hn = data.nodeMap.get(hoveredNodeId);
            if (hn != null) {
                int vis = nodeVisibility(hn);
                if (vis == 2) {
                    int st = nodeState(hn);
                    String stLabel = st == 2 ? "§a✓ 已解锁 / 已破译" : "§e◈ 当前纪元可推进目标";
                    List<Text> tip = List.of(
                            Text.literal("E" + hn.era() + " · " + hn.title()),
                            Text.literal(stLabel),
                            Text.literal("§b左键查看逐条工艺链 · 双击查配方")
                    );
                    UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, THEME, tip);
                } else if (vis == 1) {
                    List<Text> tip = List.of(
                            Text.literal("§7??? · 未知科技信号"),
                            Text.literal("§8🔒 尚未探索 · 请在算力终端破译 E" + hn.era() + " 纪元")
                    );
                    UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, THEME, tip);
                }
            }
        }

        super.render(context, mouseX, mouseY, delta);
    }

    private void renderTopBar(DrawContext ctx, int mouseX, int mouseY, long elapsed) {
        ctx.fill(0, 0, this.width, TOP_BAR_H, 0xFF0B1424);
        ctx.fill(0, TOP_BAR_H - 1, this.width, TOP_BAR_H, 0xFF1F4D73);
        ctx.fill(0, 0, this.width, 1, THEME.accentPrimary());

        // 标题 + 呼吸灯
        float pulse = 0.55f + 0.45f * (float) Math.sin(elapsed / 320.0);
        ctx.fill(7, 10, 12, 15, UegTheme.withAlpha(0xFF4BFFAE, pulse));
        String brand = "湮灭：以太纪元";
        ctx.drawText(this.textRenderer, Text.literal(brand), 16, 9, THEME.accentSecondary(), true);

        int x = 16 + this.textRenderer.getWidth(brand) + 10;

        // 轨道筛选按钮
        String[][] tracks = {
                {"all", "全部"},
                {"industry", "工业"},
                {"energy", "能源"},
                {"element", "元素"},
                {"explore", "探索"}
        };
        for (String[] tr : tracks) {
            int bw = this.textRenderer.getWidth(tr[1]) + 10;
            boolean sel = activeTrack.equals(tr[0]);
            boolean hov = UegPrimitives.isInside(mouseX, mouseY, x, 6, bw, 16);
            int border = sel ? THEME.accentPrimary() : (hov ? THEME.borderMid() : THEME.borderDim());
            ctx.fill(x, 6, x + bw, 22, border);
            ctx.fill(x + 1, 7, x + bw - 1, 21, sel ? 0xFF133652 : 0xFF0E1B30);
            ctx.drawText(this.textRenderer, Text.literal(tr[1]), x + 5, 10, sel ? 0xFFFFFFFF : THEME.textSecondary(), sel);
            trackBoxes.add(new ClickBox(x, 6, bw, 16, tr[0]));
            x += bw + 3;
        }

        x += 6;
        // E0~E6 快速定位（仅显示已探索到的纪元；创造模式全显）
        int rightReserve = 128;
        int maxShownEra = ClientResearchCache.isCreativeBypass() ? 6 : ClientResearchCache.getMaxUnlockedEra();
        if (x + (maxShownEra + 1) * 21 < this.width - rightReserve) {
            for (EraInfo era : data.eras) {
                if (era.era() > maxShownEra) continue;
                int bw = 19;
                boolean cur = era.era() == ClientResearchCache.getMaxUnlockedEra();
                boolean hov = UegPrimitives.isInside(mouseX, mouseY, x, 6, bw, 16);
                ctx.fill(x, 6, x + bw, 22, cur ? era.color() : (hov ? THEME.borderMid() : THEME.borderDim()));
                ctx.fill(x + 1, 7, x + bw - 1, 21, 0xFF0C1729);
                int tw = this.textRenderer.getWidth(era.code());
                ctx.drawText(this.textRenderer, Text.literal(era.code()), x + (bw - tw) / 2, 10, era.color(), false);
                eraBoxes.add(new ClickBox(x, 6, bw, 16, String.valueOf(era.era())));
                x += bw + 2;
            }
        }

        // 右上角功能组：[重置] [终端] [×]
        int closeX = this.width - 21;
        boolean closeHov = UegPrimitives.isInside(mouseX, mouseY, closeX, 6, 15, 16);
        ctx.fill(closeX, 6, closeX + 15, 22, closeHov ? 0xFF8C2D2D : THEME.borderDim());
        ctx.drawText(this.textRenderer, Text.literal("×"), closeX + 5, 10, 0xFFFFB8B8, false);
        closeBox = new ClickBox(closeX, 6, 15, 16, "close");

        String termLabel = "随身终端";
        int termW = this.textRenderer.getWidth(termLabel) + 10;
        int termX = closeX - termW - 4;
        boolean termHov = UegPrimitives.isInside(mouseX, mouseY, termX, 6, termW, 16);
        ctx.fill(termX, 6, termX + termW, 22, termHov ? THEME.accentSecondary() : THEME.accentPrimary());
        ctx.fill(termX + 1, 7, termX + termW - 1, 21, 0xFF102A42);
        ctx.drawText(this.textRenderer, Text.literal(termLabel), termX + 5, 10, 0xFFD9F7FF, false);
        terminalBox = new ClickBox(termX, 6, termW, 16, "terminal");

        String rstLabel = "居中";
        int rstW = this.textRenderer.getWidth(rstLabel) + 8;
        int rstX = termX - rstW - 4;
        boolean rstHov = UegPrimitives.isInside(mouseX, mouseY, rstX, 6, rstW, 16);
        ctx.fill(rstX, 6, rstX + rstW, 22, rstHov ? THEME.borderMid() : THEME.borderDim());
        ctx.fill(rstX + 1, 7, rstX + rstW - 1, 21, 0xFF0E1A2E);
        ctx.drawText(this.textRenderer, Text.literal(rstLabel), rstX + 4, 10, THEME.textSecondary(), false);
        resetViewBox = new ClickBox(rstX, 6, rstW, 16, "reset");
    }

    private void renderCanvas(DrawContext ctx, int mouseX, int mouseY, long elapsed) {
        int cw = canvasWidth();
        int ch = canvasHeight();
        int cy0 = TOP_BAR_H;

        ctx.enableScissor(0, cy0, cw, cy0 + ch);

        // 1. 科技星轨暗格背景
        int step = Math.max(14, Math.round(28 * zoom));
        int offX = Math.floorMod(Math.round(panX), step);
        int offY = Math.floorMod(Math.round(panY), step);
        for (int gx = offX; gx < cw; gx += step) {
            ctx.fill(gx, cy0, gx + 1, cy0 + ch, 0x1229B8E8);
        }
        for (int gy = cy0 + offY; gy < cy0 + ch; gy += step) {
            ctx.fill(0, gy, cw, gy + 1, 0x1229B8E8);
        }

        // 2. Era 垂直分带与顶部时代铭牌（仅绘制包含可见节点的已探索纪元）
        Map<Integer, float[]> eraBounds = new HashMap<>();
        for (TechNode n : data.nodes) {
            if (nodeVisibility(n) == 0) continue;
            float wx = n.worldX();
            eraBounds.compute(n.era(), (k, v) -> {
                if (v == null) return new float[]{wx, wx + NODE_W};
                v[0] = Math.min(v[0], wx);
                v[1] = Math.max(v[1], wx + NODE_W);
                return v;
            });
        }
        int unlockedEra = ClientResearchCache.isCreativeBypass() ? 6 : ClientResearchCache.getMaxUnlockedEra();
        for (EraInfo era : data.eras) {
            float[] b = eraBounds.get(era.era());
            if (b == null) continue;
            int sx1 = Math.round(panX + (b[0] - 8.0f) * zoom);
            int sx2 = Math.round(panX + (b[1] + 8.0f) * zoom);
            if (sx2 < 0 || sx1 > cw) continue;
            int bg = (era.era() % 2 == 0) ? 0x1612243E : 0x0C1A3354;
            ctx.fill(sx1, cy0, sx2, cy0 + ch, bg);
            ctx.fill(sx1, cy0, sx1 + 1, cy0 + ch, 0x2638D4F8);

            // 时代顶栏标签（未破译前沿不剧透时代名）
            String tag = era.era() <= unlockedEra ? (era.code() + " · " + era.name()) : (era.code() + " · ???");
            int col = era.era() <= unlockedEra ? era.color() : 0xFF6B85A4;
            ctx.fill(sx1 + 2, cy0 + 4, Math.min(sx2 - 2, sx1 + this.textRenderer.getWidth(tag) + 12), cy0 + 18, 0xCC0A1526);
            ctx.fill(sx1 + 2, cy0 + 4, sx1 + 4, cy0 + 18, col);
            ctx.drawText(this.textRenderer, Text.literal(tag), sx1 + 7, cy0 + 7, col, false);
        }

        // 3. 节点间电路正交连线（仅连接可见节点，隐藏未探索深层）
        float pulseT = (elapsed % 1800L) / 1800.0f;
        for (TechNode n : data.nodes) {
            int nVis = nodeVisibility(n);
            if (nVis == 0) continue;
            boolean nMatch = matchesTrack(n);
            int nState = nodeState(n);
            for (String pid : n.parents()) {
                TechNode pn = data.nodeMap.get(pid);
                if (pn == null || nodeVisibility(pn) == 0) continue;
                boolean highlight = selectedNodeId.equals(n.id()) || selectedNodeId.equals(pid);
                int pState = nodeState(pn);
                int x1 = Math.round(panX + (pn.worldX() + NODE_W) * zoom);
                int y1 = cy0 + Math.round(panY + (pn.worldY() + NODE_H * 0.5f) * zoom);
                int x2 = Math.round(panX + n.worldX() * zoom);
                int y2 = cy0 + Math.round(panY + (n.worldY() + NODE_H * 0.5f) * zoom);
                int mx = (x1 + x2) / 2;

                int col;
                if (highlight) {
                    col = 0xFF7CEBFF;
                } else if (pState == 2 && nState == 2) {
                    col = 0xCC4FE89A;
                } else if (pState == 2 && nState == 1) {
                    col = 0xCCF5C84B;
                } else {
                    col = nMatch ? 0x662C4A70 : 0x26223652;
                }
                int thick = highlight ? 2 : 1;
                drawOrthoEdge(ctx, x1, y1, mx, x2, y2, thick, col);

                // 活跃/选中连线上流动的数据光点
                if (highlight || (pState == 2 && nState == 1)) {
                    drawEdgePulse(ctx, x1, y1, mx, x2, y2, pulseT, highlight ? 0xFFFFFFFF : 0xFFFFE580);
                }
            }
        }

        // 4. 节点卡片（严格执行战争迷雾：vis=0 隐藏，vis=1 仅显示 ??? 轮廓）
        for (TechNode n : data.nodes) {
            int vis = nodeVisibility(n);
            if (vis == 0) continue;
            int nx = Math.round(panX + n.worldX() * zoom);
            int ny = cy0 + Math.round(panY + n.worldY() * zoom);
            int nw = Math.max(48, Math.round(NODE_W * zoom));
            int nh = Math.max(22, Math.round(NODE_H * zoom));
            if (nx + nw < 0 || nx > cw || ny + nh < cy0 || ny > cy0 + ch) {
                continue;
            }
            boolean match = matchesTrack(n);
            boolean hov = mouseX < cw && mouseY > cy0 && mouseY < cy0 + ch
                    && UegPrimitives.isInside(mouseX, mouseY, nx, ny, nw, nh);
            if (hov) {
                hoveredNodeId = n.id();
            }
            boolean sel = selectedNodeId.equals(n.id());
            int state = nodeState(n);
            TrackInfo ti = data.trackMap.get(n.track());
            int trackCol = vis == 1 ? 0xFF475E7A : (ti != null ? ti.color() : THEME.accentPrimary());

            int borderCol;
            if (sel) {
                borderCol = 0xFF7CEBFF;
            } else if (vis == 1) {
                borderCol = hov ? 0xAA6A88AC : 0x88263E5E;
            } else if (state == 2) {
                borderCol = 0xFF4EE898;
            } else if (state == 1) {
                float p = 0.65f + 0.35f * (float) Math.sin(elapsed / 260.0);
                borderCol = UegTheme.withAlpha(0xFFF5C84B, p);
            } else {
                borderCol = hov ? THEME.borderMid() : 0x99263E5E;
            }

            int fillBg = sel ? 0xEE132C4A : (vis == 1 ? 0xCC0A1220 : (state == 2 ? 0xE60C2422 : (state == 1 ? 0xE61E1D12 : 0xDD0B1526)));
            if (!match && !sel) {
                fillBg = UegTheme.withAlpha(fillBg, 0.42f);
                borderCol = UegTheme.withAlpha(borderCol, 0.35f);
            }

            // 卡片主体 + 左侧轨道色条
            ctx.fill(nx, ny, nx + nw, ny + nh, borderCol);
            ctx.fill(nx + 1, ny + 1, nx + nw - 1, ny + nh - 1, fillBg);
            ctx.fill(nx + 1, ny + 1, nx + 3, ny + nh - 1, match ? trackCol : UegTheme.withAlpha(trackCol, 0.35f));

            if (sel || hov) {
                UegPrimitives.drawCornerBrackets(ctx, nx - 1, ny - 1, nw + 2, nh + 2, 5,
                        sel ? 0xFFFFFFFF : THEME.accentSecondary());
            }

            // 左侧图标槽：vis==1 时仅画问号，绝不泄露天机图标
            int iconBox = Math.max(14, Math.min(nh - 6, Math.round(22 * zoom)));
            int ix = nx + 5;
            int iy = ny + (nh - iconBox) / 2;
            ctx.fill(ix, iy, ix + iconBox, iy + iconBox, 0xFF070E1A);
            ctx.fill(ix, iy, ix + iconBox, iy + 1, UegTheme.withAlpha(trackCol, 0.55f));
            if (vis == 1) {
                int qw = this.textRenderer.getWidth("?");
                ctx.drawText(this.textRenderer, Text.literal("?"), ix + (iconBox - qw) / 2, iy + (iconBox - 8) / 2, 0xFF7B93B0, true);
            } else {
                ItemStack iconStack = resolveIcon(n.iconId());
                float itemScale = Math.max(0.65f, Math.min(1.15f, (iconBox - 2) / 16.0f));
                ctx.getMatrices().push();
                ctx.getMatrices().translate(ix + (iconBox - 16.0f * itemScale) * 0.5f,
                        iy + (iconBox - 16.0f * itemScale) * 0.5f, 0.0f);
                ctx.getMatrices().scale(itemScale, itemScale, 1.0f);
                ctx.drawItem(iconStack, 0, 0);
                ctx.getMatrices().pop();
            }

            // 已完成角标绿点
            if (vis == 2 && state == 2) {
                ctx.fill(ix + iconBox - 4, iy + iconBox - 4, ix + iconBox + 1, iy + iconBox + 1, 0xFF3CE88E);
            }

            // 标题与时代徽章
            int tx = ix + iconBox + 4;
            int availW = Math.max(16, (nx + nw - 3) - tx);
            String rawTitle = vis == 1 ? "???（未探索）" : n.title();
            String title = trimText(rawTitle, Math.round(availW / 0.78f));
            int titleCol = !match && !sel ? 0x6694ABC6 : (vis == 1 ? 0xFF7D95B2 : 0xFFF0F8FF);
            UegPrimitives.drawTelemetryText(ctx, this.textRenderer, title, tx, ny + 5, availW, "left", titleCol);

            if (nh >= 26) {
                String sub = vis == 1
                        ? ("E" + n.era() + " · 🔒 待破译")
                        : ("E" + n.era() + " · " + (ti != null ? ti.shortName() : n.track()) + (state == 2 ? " ✓" : " ◈"));
                int subCol = vis == 1 ? 0xFF5D7694 : (state == 2 ? 0xFF5CE89A : 0xFFF5C84B);
                UegPrimitives.drawTelemetryText(ctx, this.textRenderer, sub, tx, ny + nh - 12, availW, "left", subCol);
            }
        }

        // 右边分隔亮线
        ctx.fill(cw - 1, cy0, cw, cy0 + ch, 0xFF1F4D73);
        ctx.disableScissor();
    }

    private void renderInspector(DrawContext ctx, int mouseX, int mouseY, long elapsed) {
        int cw = canvasWidth();
        int dw = drawerWidth();
        int y0 = TOP_BAR_H;
        int dh = canvasHeight();

        ctx.fill(cw, y0, cw + dw, y0 + dh, 0xFF0A1322);
        TechNode node = data.nodeMap.get(selectedNodeId);
        if (node == null) return;
        int vis = nodeVisibility(node);
        if (vis < 2) {
            inspectRecipeBox = null;
            int pad = 8;
            int hx = cw + pad;
            int hy = y0 + 12;
            int contentW = dw - pad * 2;
            ctx.fill(hx, hy, hx + 26, hy + 26, 0xFF364B63);
            ctx.fill(hx + 1, hy + 1, hx + 25, hy + 25, 0xFF070E1A);
            ctx.drawText(this.textRenderer, Text.literal("?"), hx + 10, hy + 9, 0xFF8AA4C0, true);
            ctx.drawText(this.textRenderer, Text.literal("未知科技信号 ???"), hx + 32, hy + 4, 0xFFB4C8DE, true);
            ctx.drawText(this.textRenderer, Text.literal("🔒 尚未探索 · 需破译 E" + node.era()), hx + 32, hy + 16, 0xFF7B93B0, false);

            int curY = hy + 38;
            String msg = "该科技分支尚未破译，为防止剧透已屏蔽具体蓝图、物品与工艺链。请先完成前置节点，并在【UEG 数据衍化算力终端】安装对应算力配件破译 E" + node.era() + " 纪元。";
            for (OrderedText line : this.textRenderer.wrapLines(Text.literal(msg), contentW - 4)) {
                ctx.drawText(this.textRenderer, line, hx + 2, curY, 0xFF9EB4CC, false);
                curY += 10;
            }
            return;
        }

        EraInfo eraInfo = data.eras.stream().filter(e -> e.era() == node.era()).findFirst()
                .orElse(new EraInfo(node.era(), "E" + node.era(), "", "", THEME.accentPrimary()));
        TrackInfo trackInfo = data.trackMap.get(node.track());
        int state = nodeState(node);

        // 顶部节点头卡（固定不滚动）
        int pad = 8;
        int hx = cw + pad;
        int hy = y0 + 8;
        ctx.fill(hx, hy, hx + 26, hy + 26, THEME.accentPrimary());
        ctx.fill(hx + 1, hy + 1, hx + 25, hy + 25, 0xFF070E1A);
        ctx.drawItem(resolveIcon(node.iconId()), hx + 5, hy + 5);

        int titleX = hx + 31;
        int titleW = dw - pad * 2 - 31;
        List<OrderedText> titleLines = this.textRenderer.wrapLines(Text.literal(node.title()), Math.max(40, titleW));
        for (int i = 0; i < Math.min(2, titleLines.size()); i++) {
            ctx.drawText(this.textRenderer, titleLines.get(i), titleX, hy + i * 10, 0xFFF0F8FF, true);
        }
        String badge = eraInfo.code() + " · " + (trackInfo != null ? trackInfo.shortName() : node.track());
        ctx.drawText(this.textRenderer, Text.literal(badge), titleX, hy + 21, eraInfo.color(), false);

        // 状态条
        int statusY = hy + 32;
        int statusCol = state == 2 ? 0xFF4EE898 : (state == 1 ? 0xFFF5C84B : 0xFF7B93B0);
        String statusText = state == 2 ? "✓ 已破译 / 已解锁" : (state == 1 ? "◈ 当前纪元可推进" : "🔒 待解锁（需破译 " + eraInfo.code() + "）");
        ctx.fill(hx, statusY, cw + dw - pad, statusY + 14, 0xFF0F1D33);
        ctx.fill(hx, statusY, hx + 2, statusY + 14, statusCol);
        ctx.drawText(this.textRenderer, Text.literal(statusText), hx + 6, statusY + 3, statusCol, false);

        // 中部可滚动正文区
        int bodyTop = statusY + 18;
        int footerH = 26;
        int bodyBot = y0 + dh - footerH;
        int contentW = dw - pad * 2;

        ctx.enableScissor(cw + 2, bodyTop, cw + dw - 2, bodyBot);
        int curY = bodyTop - inspectorScroll;

        // 1) 逐步骤工艺链（一条一条写清 原料 ─(机器)→ 成品）
        if (!node.chains().isEmpty()) {
            curY = drawSectionTitle(ctx, hx, curY, contentW, "逐步骤工艺链（一条一条）");
            for (String chain : node.chains()) {
                for (OrderedText line : this.textRenderer.wrapLines(Text.literal("▸ " + chain), contentW - 4)) {
                    ctx.drawText(this.textRenderer, line, hx + 2, curY, 0xFF8EE8FF, false);
                    curY += 10;
                }
                curY += 3;
            }
            curY += 3;
        }

        // 2) 节点说明
        curY = drawSectionTitle(ctx, hx, curY, contentW, "节点档案");
        for (OrderedText line : this.textRenderer.wrapLines(Text.literal(node.description()), contentW - 4)) {
            ctx.drawText(this.textRenderer, line, hx + 2, curY, 0xFFD4E6FA, false);
            curY += 10;
        }
        curY += 6;

        // 3) 推进指引
        curY = drawSectionTitle(ctx, hx, curY, contentW, "推进指引");
        for (OrderedText line : this.textRenderer.wrapLines(Text.literal(node.unlockHint()), contentW - 4)) {
            ctx.drawText(this.textRenderer, line, hx + 2, curY, 0xFFF5D88A, false);
            curY += 10;
        }
        curY += 6;

        // 4) 前置依赖（可点击跳转）
        curY = drawSectionTitle(ctx, hx, curY, contentW, "前置节点");
        if (node.parents().isEmpty()) {
            ctx.drawText(this.textRenderer, Text.literal("起始节点（无前置）"), hx + 2, curY, 0xFF758DA8, false);
            curY += 12;
        } else {
            curY = drawNodeLinkChips(ctx, hx, curY, contentW, node.parents(), bodyTop, bodyBot, mouseX, mouseY);
        }
        curY += 4;

        // 5) 后续解锁（隐藏深层未探索节点，前沿仅显示 ???）
        curY = drawSectionTitle(ctx, hx, curY, contentW, "后续分支");
        List<String> kids = data.childrenMap.getOrDefault(node.id(), Collections.emptyList());
        if (kids.isEmpty()) {
            ctx.drawText(this.textRenderer, Text.literal("该分支已达终局"), hx + 2, curY, 0xFF758DA8, false);
            curY += 12;
        } else {
            curY = drawNodeLinkChips(ctx, hx, curY, contentW, kids, bodyTop, bodyBot, mouseX, mouseY);
        }
        curY += 4;

        // 6) 真实合成配方明细
        if (!node.recipes().isEmpty()) {
            curY = drawSectionTitle(ctx, hx, curY, contentW, "核心配方明细");
            for (RecipePreview rp : node.recipes()) {
                ctx.drawText(this.textRenderer, Text.literal("▸ " + rp.kind()), hx + 2, curY, 0xFFF5B841, false);
                curY += 10;
                String inStr = "输入: " + String.join(" + ", rp.inputs());
                for (OrderedText line : this.textRenderer.wrapLines(Text.literal(inStr), contentW - 6)) {
                    ctx.drawText(this.textRenderer, line, hx + 4, curY, 0xFFB8D4EE, false);
                    curY += 9;
                }
                for (OrderedText line : this.textRenderer.wrapLines(Text.literal("产出: " + rp.output()), contentW - 6)) {
                    ctx.drawText(this.textRenderer, line, hx + 4, curY, 0xFF5CE89A, false);
                    curY += 9;
                }
                curY += 4;
            }
        }

        int totalH = (curY + inspectorScroll) - bodyTop;
        int maxScroll = Math.max(0, totalH - (bodyBot - bodyTop) + 8);
        if (inspectorScroll > maxScroll) inspectorScroll = maxScroll;
        ctx.disableScissor();

        // 底部固定操作按钮：[查配方 / 跳终端] + [定位]
        int fy = y0 + dh - footerH + 4;
        ctx.fill(cw + 1, y0 + dh - footerH, cw + dw, y0 + dh - footerH + 1, 0xFF1F4D73);
        int focusW = 36;
        int recipeW = contentW - focusW - 4;
        boolean recHov = UegPrimitives.isInside(mouseX, mouseY, hx, fy, recipeW, 18);
        ctx.fill(hx, fy, hx + recipeW, fy + 18, recHov ? THEME.accentSecondary() : THEME.accentPrimary());
        ctx.fill(hx + 1, fy + 1, hx + recipeW - 1, fy + 17, 0xFF0E2B44);
        String recTxt = "查配方 / 跳终端";
        int rtw = this.textRenderer.getWidth(recTxt);
        ctx.drawText(this.textRenderer, Text.literal(recTxt), hx + (recipeW - rtw) / 2, fy + 5, 0xFFFFFFFF, true);
        inspectRecipeBox = new ClickBox(hx, fy, recipeW, 18, node.id());

        int fx = hx + recipeW + 4;
        boolean focHov = UegPrimitives.isInside(mouseX, mouseY, fx, fy, focusW, 18);
        ctx.fill(fx, fy, fx + focusW, fy + 18, focHov ? THEME.borderMid() : THEME.borderDim());
        ctx.fill(fx + 1, fy + 1, fx + focusW - 1, fy + 17, 0xFF0E1B30);
        int ftw = this.textRenderer.getWidth("定位");
        ctx.drawText(this.textRenderer, Text.literal("定位"), fx + (focusW - ftw) / 2, fy + 5, THEME.textPrimary(), false);
        focusNodeBox = new ClickBox(fx, fy, focusW, 18, node.id());
    }

    private int drawSectionTitle(DrawContext ctx, int x, int y, int w, String title) {
        ctx.fill(x, y, x + w, y + 12, 0xFF102038);
        ctx.fill(x, y, x + 2, y + 12, THEME.accentPrimary());
        ctx.drawText(this.textRenderer, Text.literal(title), x + 5, y + 2, THEME.accentSecondary(), false);
        return y + 15;
    }

    private int drawNodeLinkChips(DrawContext ctx, int x, int y, int w, List<String> ids,
                                  int clipTop, int clipBot, int mouseX, int mouseY) {
        int shown = 0;
        for (String id : ids) {
            TechNode target = data.nodeMap.get(id);
            if (target == null) continue;
            int tVis = nodeVisibility(target);
            if (tVis == 0) continue;
            shown++;
            String label = tVis == 1
                    ? ("▸ E" + target.era() + " ???（未探索）")
                    : ("▸ E" + target.era() + " " + trimText(target.title(), w - 26));
            boolean visible = y + 14 >= clipTop && y <= clipBot;
            boolean hov = visible && UegPrimitives.isInside(mouseX, mouseY, x, y, w, 14);
            ctx.fill(x, y, x + w, y + 14, hov ? THEME.accentPrimary() : 0xFF1A3150);
            ctx.fill(x + 1, y + 1, x + w - 1, y + 13, hov ? 0xFF153456 : 0xFF0E1C32);
            ctx.drawText(this.textRenderer, Text.literal(label), x + 4, y + 3,
                    tVis == 1 ? 0xFF7B93B0 : (hov ? 0xFFFFFFFF : 0xFFD4EAFF), false);
            if (visible) {
                linkBoxes.add(new ClickBox(x, Math.max(clipTop, y), w, Math.min(clipBot, y + 14) - Math.max(clipTop, y), id));
            }
            y += 16;
        }
        if (shown == 0) {
            ctx.drawText(this.textRenderer, Text.literal("后续分支待探索解锁"), x + 2, y, 0xFF758DA8, false);
            y += 12;
        }
        return y;
    }

    private void renderBottomBar(DrawContext ctx, int mouseX, int mouseY) {
        int by = this.height - BOT_BAR_H;
        ctx.fill(0, by, this.width, this.height, 0xFF0B1424);
        ctx.fill(0, by, this.width, by + 1, 0xFF1F4D73);

        int mask = ClientResearchCache.getElementMask();
        boolean creative = ClientResearchCache.isCreativeBypass();
        int count = creative ? 11 : ClientResearchCache.unlockedElementCount();
        String head = "11 元素(" + count + "/11):";
        ctx.drawText(this.textRenderer, Text.literal(head), 8, by + 7, THEME.textSecondary(), false);

        int ex = 8 + this.textRenderer.getWidth(head) + 6;
        for (ElementType el : ElementType.VALUES) {
            boolean unlocked = creative || (mask & (1 << el.ordinal())) != 0;
            int bw = 16;
            boolean hov = UegPrimitives.isInside(mouseX, mouseY, ex, by + 3, bw, 16);
            int border = unlocked ? el.primaryColor() : (hov ? THEME.borderMid() : 0xFF233854);
            ctx.fill(ex, by + 3, ex + bw, by + 19, border);
            ctx.fill(ex + 1, by + 4, ex + bw - 1, by + 18, unlocked ? 0xFF132238 : 0xFF0A111D);
            String label = unlocked ? el.nameZh() : "?";
            int tw = this.textRenderer.getWidth(label);
            ctx.drawText(this.textRenderer, Text.literal(label), ex + (bw - tw) / 2, by + 7,
                    unlocked ? el.primaryColor() : 0xFF566B85, unlocked);
            if (unlocked) {
                elementBoxes.add(new ClickBox(ex, by + 3, bw, 16, el.id()));
            }
            ex += bw + 3;
        }

        String hint = "左键拖拽 · 滚轮缩放 · 双击查配方 · [H]科技树 [K]终端";
        int hw = this.textRenderer.getWidth(hint);
        if (ex + hw + 12 < this.width) {
            ctx.drawText(this.textRenderer, Text.literal(hint), this.width - hw - 8, by + 7, 0xFF6F90B2, false);
        }
    }

    private void drawOrthoEdge(DrawContext ctx, int x1, int y1, int mx, int x2, int y2, int thick, int col) {
        drawHLine(ctx, x1, mx, y1, thick, col);
        drawVLine(ctx, mx, y1, y2, thick, col);
        drawHLine(ctx, mx, x2, y2, thick, col);
    }

    private void drawEdgePulse(DrawContext ctx, int x1, int y1, int mx, int x2, int y2, float t, int col) {
        float d1 = Math.abs(mx - x1);
        float d2 = Math.abs(y2 - y1);
        float d3 = Math.abs(x2 - mx);
        float total = Math.max(1.0f, d1 + d2 + d3);
        float dist = t * total;
        int px, py;
        if (dist <= d1) {
            float r = d1 <= 0.1f ? 0 : dist / d1;
            px = Math.round(x1 + (mx - x1) * r);
            py = y1;
        } else if (dist <= d1 + d2) {
            float r = d2 <= 0.1f ? 0 : (dist - d1) / d2;
            px = mx;
            py = Math.round(y1 + (y2 - y1) * r);
        } else {
            float r = d3 <= 0.1f ? 0 : (dist - d1 - d2) / d3;
            px = Math.round(mx + (x2 - mx) * r);
            py = y2;
        }
        ctx.fill(px - 1, py - 1, px + 2, py + 2, col);
    }

    private static void drawHLine(DrawContext ctx, int x1, int x2, int y, int thick, int col) {
        int a = Math.min(x1, x2);
        int b = Math.max(x1, x2);
        ctx.fill(a, y, b + thick, y + thick, col);
    }

    private static void drawVLine(DrawContext ctx, int x, int y1, int y2, int thick, int col) {
        int a = Math.min(y1, y2);
        int b = Math.max(y1, y2);
        ctx.fill(x, a, x + thick, b + thick, col);
    }

    private boolean matchesTrack(TechNode n) {
        return "all".equals(activeTrack) || activeTrack.equals(n.track());
    }

    private String trimText(String text, int maxPx) {
        if (text == null) return "";
        if (this.textRenderer.getWidth(text) <= maxPx) return text;
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < text.length(); i++) {
            sb.append(text.charAt(i));
            if (this.textRenderer.getWidth(sb + "…") > maxPx) {
                if (sb.length() > 1) sb.setLength(sb.length() - 1);
                return sb + "…";
            }
        }
        return text;
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        int mx = (int) mouseX;
        int my = (int) mouseY;
        if (button != 0 && button != 2) {
            return super.mouseClicked(mouseX, mouseY, button);
        }

        if (button == 0) {
            if (closeBox != null && closeBox.hit(mx, my)) {
                this.close();
                return true;
            }
            if (terminalBox != null && terminalBox.hit(mx, my)) {
                playSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.1f);
                if (this.client != null) {
                    this.client.setScreen(new UegPortableTerminalScreen(this));
                }
                return true;
            }
            if (resetViewBox != null && resetViewBox.hit(mx, my)) {
                playSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.05f);
                centerOnEra(Math.min(6, ClientResearchCache.getMaxUnlockedEra()));
                return true;
            }
            for (ClickBox cb : trackBoxes) {
                if (cb.hit(mx, my)) {
                    activeTrack = cb.payload();
                    playSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.12f);
                    return true;
                }
            }
            for (ClickBox cb : eraBoxes) {
                if (cb.hit(mx, my)) {
                    centerOnEra(Integer.parseInt(cb.payload()));
                    playSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.15f);
                    return true;
                }
            }
            for (ClickBox cb : elementBoxes) {
                if (cb.hit(mx, my)) {
                    playSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.15f);
                    if (this.client != null) {
                        this.client.setScreen(new UegPortableTerminalScreen(this, 3, null));
                    }
                    return true;
                }
            }
            if (inspectRecipeBox != null && inspectRecipeBox.hit(mx, my)) {
                TechNode n = data.nodeMap.get(inspectRecipeBox.payload());
                if (n != null && nodeVisibility(n) == 2) {
                    playSound(AetherSounds.UI_CLICK_BLIP, 0.5f, 1.18f);
                    UegPortableTerminalScreen.openForItem(this, resolveIcon(n.iconId()));
                }
                return true;
            }
            if (focusNodeBox != null && focusNodeBox.hit(mx, my)) {
                TechNode n = data.nodeMap.get(focusNodeBox.payload());
                if (n != null) {
                    centerOnNode(n);
                    playSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.08f);
                }
                return true;
            }
            for (ClickBox cb : linkBoxes) {
                if (cb.hit(mx, my)) {
                    TechNode target = data.nodeMap.get(cb.payload());
                    if (target != null) {
                        selectedNodeId = target.id();
                        inspectorScroll = 0;
                        centerOnNode(target);
                        playSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.12f);
                    }
                    return true;
                }
            }
        }

        // 画布内拖拽与节点点击
        if (mx < canvasWidth() && my > TOP_BAR_H && my < this.height - BOT_BAR_H) {
            dragging = true;
            didDragMove = false;
            dragLastX = mouseX;
            dragLastY = mouseY;
            if (button == 0 && hoveredNodeId != null) {
                long now = Util.getMeasuringTimeMs();
                if (hoveredNodeId.equals(lastClickNodeId) && now - lastClickMs < 360L) {
                    TechNode n = data.nodeMap.get(hoveredNodeId);
                    if (n != null && nodeVisibility(n) == 2) {
                        playSound(AetherSounds.UI_CLICK_BLIP, 0.5f, 1.2f);
                        UegPortableTerminalScreen.openForItem(this, resolveIcon(n.iconId()));
                        return true;
                    }
                }
                lastClickMs = now;
                lastClickNodeId = hoveredNodeId;
                selectedNodeId = hoveredNodeId;
                inspectorScroll = 0;
                playSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.1f);
            }
            return true;
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }

    @Override
    public boolean mouseDragged(double mouseX, double mouseY, int button, double deltaX, double deltaY) {
        if (dragging) {
            double dx = mouseX - dragLastX;
            double dy = mouseY - dragLastY;
            if (Math.abs(dx) > 1.0 || Math.abs(dy) > 1.0) {
                didDragMove = true;
            }
            panX += (float) dx;
            panY += (float) dy;
            dragLastX = mouseX;
            dragLastY = mouseY;
            return true;
        }
        return super.mouseDragged(mouseX, mouseY, button, deltaX, deltaY);
    }

    @Override
    public boolean mouseReleased(double mouseX, double mouseY, int button) {
        if (dragging) {
            dragging = false;
            return true;
        }
        return super.mouseReleased(mouseX, mouseY, button);
    }

    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double horizontalAmount, double verticalAmount) {
        if (mouseX >= canvasWidth()) {
            inspectorScroll = Math.max(0, inspectorScroll - (int) Math.round(verticalAmount * 18.0));
            return true;
        }
        if (mouseY > TOP_BAR_H && mouseY < this.height - BOT_BAR_H) {
            float oldZoom = zoom;
            float factor = verticalAmount > 0 ? 1.12f : 0.89f;
            zoom = Math.max(0.50f, Math.min(1.45f, zoom * factor));
            float mx = (float) mouseX;
            float my = (float) (mouseY - TOP_BAR_H);
            panX = mx - (mx - panX) * (zoom / oldZoom);
            panY = my - (my - panY) * (zoom / oldZoom);
            return true;
        }
        return super.mouseScrolled(mouseX, mouseY, horizontalAmount, verticalAmount);
    }

    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        if (keyCode == GLFW.GLFW_KEY_H) {
            this.close();
            return true;
        }
        if (keyCode == GLFW.GLFW_KEY_K) {
            if (this.client != null) {
                this.client.setScreen(new UegPortableTerminalScreen(this));
            }
            return true;
        }
        return super.keyPressed(keyCode, scanCode, modifiers);
    }

    private static void playSound(net.minecraft.sound.SoundEvent sound, float volume, float pitch) {
        MinecraftClient mc = MinecraftClient.getInstance();
        if (mc != null && mc.getSoundManager() != null) {
            mc.getSoundManager().play(PositionedSoundInstance.master(sound, pitch, volume));
        }
    }
}

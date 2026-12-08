using EcosDaAmazonia.Core;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using StardewModdingAPI;
using StardewValley;
using StardewValley.Menus;

namespace EcosDaAmazonia.UI;

/// <summary>
/// Interactive Stardew-styled collection & donation menu for the Casa da Memória Amazônica.
/// </summary>
public sealed class MiniMuseumMenu : IClickableMenu
{
    private readonly IModHelper helper;
    private readonly MuseumService museumService;
    private readonly MuseumState state;
    private readonly Action<MuseumState, bool> onStateChanged;

    private readonly List<ClickableComponent> slotComponents = new();
    private ClickableComponent donateAllButton = null!;
    private ClickableComponent? claimRewardButton;
    private string hoverText = string.Empty;
    private string hoverTitle = string.Empty;

    private const int MenuWidth = 860;
    private const int MenuHeight = 560;
    private const int Columns = 4;
    private const int SlotSize = 72;

    public MiniMuseumMenu(
        IModHelper helper,
        MuseumService museumService,
        MuseumState state,
        Action<MuseumState, bool> onStateChanged)
        : base(
            (Game1.uiViewport.Width - MenuWidth) / 2,
            (Game1.uiViewport.Height - MenuHeight) / 2,
            MenuWidth,
            MenuHeight,
            showUpperRightCloseButton: true)
    {
        this.helper = helper;
        this.museumService = museumService;
        this.state = state;
        this.onStateChanged = onStateChanged;

        this.BuildLayout();
    }

    private void BuildLayout()
    {
        this.slotComponents.Clear();

        int gridStartX = this.xPositionOnScreen + 88;
        int gridStartY = this.yPositionOnScreen + 150;
        int gapX = 175;
        int gapY = 96;

        for (int i = 0; i < MuseumCatalog.Items.Count; i++)
        {
            int col = i % Columns;
            int row = i / Columns;
            var bounds = new Rectangle(gridStartX + col * gapX, gridStartY + row * gapY, SlotSize, SlotSize);
            this.slotComponents.Add(new ClickableComponent(bounds, MuseumCatalog.Items[i].ItemId));
        }

        this.donateAllButton = new ClickableComponent(
            new Rectangle(this.xPositionOnScreen + 60, this.yPositionOnScreen + this.height - 88, 360, 56),
            "donate_all"
        );

        this.claimRewardButton = new ClickableComponent(
            new Rectangle(this.xPositionOnScreen + this.width - 420, this.yPositionOnScreen + this.height - 88, 360, 56),
            "claim_reward"
        );
    }

    private List<Item> FindEligibleInventoryItems()
    {
        var eligible = new List<Item>();
        var seen = new HashSet<string>(StringComparer.Ordinal);

        foreach (Item? item in Game1.player.Items)
        {
            if (item is null || item.Stack <= 0)
                continue;

            string normalized = MuseumCatalog.NormalizeItemId(item.QualifiedItemId);
            if (this.museumService.CanDonate(this.state, normalized) && seen.Add(normalized))
                eligible.Add(item);
        }

        return eligible;
    }

    public override void receiveLeftClick(int x, int y, bool playSound = true)
    {
        base.receiveLeftClick(x, y, playSound);

        if (this.donateAllButton.containsPoint(x, y))
        {
            this.DonateAllEligible();
            return;
        }

        if (this.claimRewardButton is not null
            && this.state.AchievementUnlocked
            && !this.state.GuaranaRewardClaimed
            && this.claimRewardButton.containsPoint(x, y))
        {
            this.GrantGuaranaReward();
            return;
        }

        // Allow clicking an individual missing slot if the player carries that item
        for (int i = 0; i < this.slotComponents.Count; i++)
        {
            if (this.slotComponents[i].containsPoint(x, y))
            {
                string targetItemId = this.slotComponents[i].name;
                this.TryDonateSingleFromInventory(targetItemId);
                return;
            }
        }
    }

    private void DonateAllEligible()
    {
        List<Item> eligible = this.FindEligibleInventoryItems();
        if (eligible.Count == 0)
        {
            Game1.playSound("cancel");
            return;
        }

        bool completedNow = false;
        foreach (Item item in eligible)
        {
            DonationResult result = this.DonateItemInternal(item);
            if (result.UnlockedAchievementNow)
                completedNow = true;
        }

        this.onStateChanged(this.state, completedNow);
        if (completedNow)
            this.GrantGuaranaReward();
    }

    private void TryDonateSingleFromInventory(string itemId)
    {
        if (!this.museumService.CanDonate(this.state, itemId))
            return;

        Item? match = Game1.player.Items.FirstOrDefault(
            it => it is not null && it.Stack > 0 && MuseumCatalog.NormalizeItemId(it.QualifiedItemId) == itemId
        );

        if (match is null)
        {
            Game1.playSound("cancel");
            return;
        }

        DonationResult result = this.DonateItemInternal(match);
        this.onStateChanged(this.state, result.UnlockedAchievementNow);
        if (result.UnlockedAchievementNow)
            this.GrantGuaranaReward();
    }

    private DonationResult DonateItemInternal(Item inventoryItem)
    {
        string normalized = MuseumCatalog.NormalizeItemId(inventoryItem.QualifiedItemId);
        DonationResult result = this.museumService.TryDonate(this.state, normalized);

        if (result.Outcome is DonationOutcome.Donated or DonationOutcome.DonatedAndCompleted)
        {
            inventoryItem.Stack--;
            if (inventoryItem.Stack <= 0)
            {
                int idx = Game1.player.Items.IndexOf(inventoryItem);
                if (idx >= 0)
                    Game1.player.Items[idx] = null;
            }

            Game1.playSound(result.UnlockedAchievementNow ? "achievement" : "newArtifact");
            Game1.addHUDMessage(new HUDMessage(
                this.helper.Translation.Get("museum.hud.donated", new
                {
                    item = inventoryItem.DisplayName,
                    donated = result.DonatedCount,
                    total = result.TotalRequired
                }),
                HUDMessage.newQuest_type
            ));
        }

        return result;
    }

    private void GrantGuaranaReward()
    {
        if (!this.museumService.TryMarkRewardClaimed(this.state))
            return;

        Item guarana = ItemRegistry.Create(ModIds.QualifiedObject(ModIds.ItemGuaranaDourado), 1);
        Game1.player.addItemByMenuIfNecessary(guarana);
        Game1.playSound("stardrop");
        Game1.addHUDMessage(new HUDMessage(
            this.helper.Translation.Get("museum.hud.completed"),
            HUDMessage.achievement_type
        ));

        this.onStateChanged(this.state, true);
    }

    public override void performHoverAction(int x, int y)
    {
        base.performHoverAction(x, y);
        this.hoverTitle = string.Empty;
        this.hoverText = string.Empty;

        for (int i = 0; i < this.slotComponents.Count; i++)
        {
            if (this.slotComponents[i].containsPoint(x, y))
            {
                MuseumItemDefinition def = MuseumCatalog.Items[i];
                bool donated = this.state.DonatedItemIds.Contains(def.ItemId);
                string status = this.helper.Translation.Get(donated ? "museum.status.donated" : "museum.status.missing");
                string cat = this.helper.Translation.Get($"museum.category.{def.Category}");
                this.hoverTitle = $"{this.helper.Translation.Get(def.DisplayNameKey)} ({status})";
                this.hoverText = $"{cat}\n\n{this.helper.Translation.Get(def.LoreKey)}";
                break;
            }
        }
    }

    public override void draw(SpriteBatch b)
    {
        b.Draw(Game1.fadeToBlackRect, Game1.graphics.GraphicsDevice.Viewport.Bounds, Color.Black * 0.6f);

        IClickableMenu.drawTextureBox(
            b,
            this.xPositionOnScreen,
            this.yPositionOnScreen,
            this.width,
            this.height,
            Color.White
        );

        // Header title & progress
        string title = this.helper.Translation.Get("museum.title");
        Vector2 titleSize = Game1.dialogueFont.MeasureString(title);
        Utility.drawTextWithShadow(
            b,
            title,
            Game1.dialogueFont,
            new Vector2(this.xPositionOnScreen + (this.width - titleSize.X) / 2f, this.yPositionOnScreen + 24),
            new Color(44, 96, 52)
        );

        string progress = this.helper.Translation.Get("museum.progress", new
        {
            donated = this.state.DonatedItemIds.Count,
            total = MuseumCatalog.TotalRequiredItems
        });
        Utility.drawTextWithShadow(
            b,
            progress,
            Game1.smallFont,
            new Vector2(this.xPositionOnScreen + 60, this.yPositionOnScreen + 86),
            Game1.textColor
        );

        string achText = this.helper.Translation.Get(
            this.state.AchievementUnlocked ? "museum.achievement.unlocked" : "museum.achievement.locked"
        );
        Utility.drawTextWithShadow(
            b,
            achText,
            Game1.smallFont,
            new Vector2(this.xPositionOnScreen + 60, this.yPositionOnScreen + 114),
            this.state.AchievementUnlocked ? new Color(184, 128, 18) : Color.DimGray
        );

        // Draw 12 collection slots
        for (int i = 0; i < MuseumCatalog.Items.Count; i++)
        {
            MuseumItemDefinition def = MuseumCatalog.Items[i];
            Rectangle rect = this.slotComponents[i].bounds;
            bool donated = this.state.DonatedItemIds.Contains(def.ItemId);

            IClickableMenu.drawTextureBox(
                b,
                rect.X,
                rect.Y,
                rect.Width,
                rect.Height,
                donated ? new Color(224, 248, 224) : new Color(235, 225, 210)
            );

            Item preview = ItemRegistry.Create(ModIds.QualifiedObject(def.ItemId), 1);
            preview.drawInMenu(
                b,
                new Vector2(rect.X + 4, rect.Y + 4),
                scaleSize: 1f,
                transparency: donated ? 1f : 0.35f,
                layerDepth: 0.9f,
                drawStackNumber: StackDrawType.Hide,
                color: donated ? Color.White : Color.Black * 0.65f,
                drawShadow: false
            );

            string shortName = this.helper.Translation.Get(def.DisplayNameKey);
            if (shortName.Length > 14)
                shortName = shortName[..13] + "…";

            b.DrawString(
                Game1.tinyFont,
                shortName,
                new Vector2(rect.X - 6, rect.Bottom + 4),
                donated ? new Color(36, 98, 44) : Color.DimGray
            );
        }

        // Donate All button
        int eligibleCount = this.FindEligibleInventoryItems().Count;
        IClickableMenu.drawTextureBox(
            b,
            this.donateAllButton.bounds.X,
            this.donateAllButton.bounds.Y,
            this.donateAllButton.bounds.Width,
            this.donateAllButton.bounds.Height,
            eligibleCount > 0 ? new Color(170, 232, 174) : Color.LightGray
        );
        string donateLabel = eligibleCount > 0
            ? this.helper.Translation.Get("museum.button.donate", new { count = eligibleCount })
            : this.helper.Translation.Get("museum.button.donate.none");
        Utility.drawTextWithShadow(
            b,
            donateLabel,
            Game1.smallFont,
            new Vector2(this.donateAllButton.bounds.X + 20, this.donateAllButton.bounds.Y + 14),
            Game1.textColor
        );

        // Claim Guaraná Dourado button (if unlocked and not yet claimed)
        if (this.claimRewardButton is not null && this.state.AchievementUnlocked && !this.state.GuaranaRewardClaimed)
        {
            IClickableMenu.drawTextureBox(
                b,
                this.claimRewardButton.bounds.X,
                this.claimRewardButton.bounds.Y,
                this.claimRewardButton.bounds.Width,
                this.claimRewardButton.bounds.Height,
                new Color(255, 224, 112)
            );
            Utility.drawTextWithShadow(
                b,
                this.helper.Translation.Get("museum.button.claim"),
                Game1.smallFont,
                new Vector2(this.claimRewardButton.bounds.X + 24, this.claimRewardButton.bounds.Y + 14),
                new Color(118, 66, 12)
            );
        }

        base.draw(b);
        this.drawMouse(b);

        if (!string.IsNullOrEmpty(this.hoverText))
            IClickableMenu.drawHoverText(b, this.hoverText, Game1.smallFont, boldTitleText: this.hoverTitle);
    }
}

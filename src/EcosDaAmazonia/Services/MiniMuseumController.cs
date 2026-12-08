using EcosDaAmazonia.Core;
using EcosDaAmazonia.UI;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using StardewModdingAPI;
using StardewValley;
using StardewValley.Buffs;

namespace EcosDaAmazonia.Services;

/// <summary>
/// Controls Casa da Memória interactions, live pedestal item visuals,
/// achievement persistence, and the Guaraná Dourado permanent blessing.
/// </summary>
public sealed class MiniMuseumController
{
    private readonly IModHelper helper;
    private readonly IMonitor monitor;
    private readonly Func<ModConfig> getConfig;
    private readonly MuseumService museumService = new();

    private MuseumState cachedState = new();

    public MiniMuseumController(IModHelper helper, IMonitor monitor, Func<ModConfig> getConfig)
    {
        this.helper = helper;
        this.monitor = monitor;
        this.getConfig = getConfig;
    }

    public MuseumState CurrentState => this.cachedState;

    public void ReloadState()
    {
        if (!Context.IsWorldReady)
            return;

        var snapshot = new Dictionary<string, string>(StringComparer.Ordinal);
        foreach (var pair in Game1.player.modData.Pairs)
            snapshot[pair.Key] = pair.Value;

        this.cachedState = this.museumService.LoadFromModData(snapshot);
    }

    public void SaveState(MuseumState state, bool justCompleted = false)
    {
        this.cachedState = state;
        var outgoing = new Dictionary<string, string>(StringComparer.Ordinal);
        this.museumService.SaveToModData(state, outgoing);
        foreach (var pair in outgoing)
            Game1.player.modData[pair.Key] = pair.Value;

        if (justCompleted)
        {
            // Notify all vanilla & Amazonian NPCs via additive ConversationTopic
            Game1.player.activeDialogueEvents[ModIds.Prefix + "TopicMuseuCompleto"] = 14;
            if (!Game1.player.mailReceived.Contains(ModIds.MailMuseuCompleto)
                && !Game1.player.mailForTomorrow.Contains(ModIds.MailMuseuCompleto))
            {
                Game1.player.mailForTomorrow.Add(ModIds.MailMuseuCompleto);
            }
        }
    }

    public void OpenMuseumMenu()
    {
        this.ReloadState();
        Game1.activeClickableMenu = new MiniMuseumMenu(
            this.helper,
            this.museumService,
            this.cachedState,
            (updated, completedNow) => this.SaveState(updated, completedNow)
        );
    }

    public void InspectGuaranaAltar()
    {
        this.ReloadState();
        string msg = this.cachedState.AchievementUnlocked
            ? this.helper.Translation.Get("museum.altar.unlocked")
            : this.helper.Translation.Get("museum.altar.locked", new
            {
                donated = this.cachedState.DonatedItemIds.Count,
                total = MuseumCatalog.TotalRequiredItems
            });
        Game1.drawObjectDialogue(msg);
    }

    public bool TryUseGuaranaDourado()
    {
        Item? active = Game1.player.ActiveObject;
        if (active is null || MuseumCatalog.NormalizeItemId(active.QualifiedItemId) != ModIds.ItemGuaranaDourado)
            return false;

        this.ReloadState();
        if (!this.museumService.TryMarkGuaranaConsumed(this.cachedState))
        {
            Game1.drawObjectDialogue(this.helper.Translation.Get("guarana.already_consumed"));
            return true;
        }

        // Permanent Stardrop-style blessing (+34 Max Stamina + full restore + Samaúma Buff)
        Game1.player.maxStamina.Value += MuseumCatalog.GuaranaMaxStaminaBonus;
        Game1.player.Stamina = Game1.player.MaxStamina;
        Game1.player.health = Game1.player.maxHealth;

        Game1.player.applyBuff(new Buff(
            id: ModIds.BuffBencaoSamauma,
            displayName: this.helper.Translation.Get("guarana.buff.name"),
            duration: 480_000,
            effects: new BuffEffects
            {
                Speed = { 1f },
                LuckLevel = { 2f },
                Defense = { 1f }
            }
        ));

        // Consume one Guaraná Dourado
        Game1.player.reduceActiveItemByOne();
        this.SaveState(this.cachedState);

        Game1.playSound("stardrop");
        Game1.drawObjectDialogue(this.helper.Translation.Get("guarana.consumed", new
        {
            bonus = MuseumCatalog.GuaranaMaxStaminaBonus
        }));
        return true;
    }

    public void RenderDonatedPedestals(SpriteBatch spriteBatch)
    {
        if (!Context.IsWorldReady
            || !this.getConfig().ShowMuseumPedestalVisuals
            || Game1.currentLocation?.Name != ModIds.LocMiniMuseu)
            return;

        float bob = (float)Math.Sin(Game1.currentGameTime.TotalGameTime.TotalSeconds * 3.0) * 3f;

        foreach (MuseumItemDefinition def in MuseumCatalog.Items)
        {
            if (!this.cachedState.DonatedItemIds.Contains(def.ItemId))
                continue;

            Item displayItem = ItemRegistry.Create(ModIds.QualifiedObject(def.ItemId), 1);
            Vector2 worldPos = new(def.PedestalTileX * Game1.tileSize, (def.PedestalTileY * Game1.tileSize) - 22 + bob * 0.5f);
            Vector2 screenPos = Game1.GlobalToLocal(Game1.viewport, worldPos);
            displayItem.drawInMenu(spriteBatch, screenPos, 0.85f, 1f, 0.85f, StackDrawType.Hide, Color.White, false);
        }

        // Render radiant Guaraná Dourado floating over the central altar (9, 4) once achievement unlocked
        if (this.cachedState.AchievementUnlocked)
        {
            Item guarana = ItemRegistry.Create(ModIds.QualifiedObject(ModIds.ItemGuaranaDourado), 1);
            Vector2 altarWorld = new(9 * Game1.tileSize, (4 * Game1.tileSize) - 28 + bob);
            Vector2 altarScreen = Game1.GlobalToLocal(Game1.viewport, altarWorld);
            guarana.drawInMenu(spriteBatch, altarScreen, 1.0f, 1f, 0.9f, StackDrawType.Hide, Color.White, false);
        }
    }
}

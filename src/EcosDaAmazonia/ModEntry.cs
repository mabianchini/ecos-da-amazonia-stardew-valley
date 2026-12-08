using EcosDaAmazonia.Core;
using EcosDaAmazonia.Integrations;
using EcosDaAmazonia.Services;
using Microsoft.Xna.Framework;
using StardewModdingAPI;
using StardewModdingAPI.Events;
using StardewValley;

namespace EcosDaAmazonia;

/// <summary>
/// SMAPI entry point for Ecos da Amazônia (Stardew Valley 1.6+, zero-conflict expansion).
/// </summary>
public sealed class ModEntry : Mod
{
    private ModConfig config = new();
    private ForestMonsterSpawner monsterSpawner = null!;
    private MiniMuseumController museumController = null!;
    private TravelService travelService = null!;

    public override void Entry(IModHelper helper)
    {
        this.config = helper.ReadConfig<ModConfig>();
        this.monsterSpawner = new ForestMonsterSpawner(helper, this.Monitor, () => this.config);
        this.museumController = new MiniMuseumController(helper, this.Monitor, () => this.config);
        this.travelService = new TravelService(helper, this.Monitor, () => this.config);

        helper.Events.GameLoop.GameLaunched += this.OnGameLaunched;
        helper.Events.GameLoop.SaveLoaded += this.OnSaveLoaded;
        helper.Events.GameLoop.DayStarted += this.OnDayStarted;
        helper.Events.GameLoop.UpdateTicked += this.OnUpdateTicked;
        helper.Events.World.NpcListChanged += this.OnNpcListChanged;
        helper.Events.Input.ButtonPressed += this.OnButtonPressed;
        helper.Events.Display.RenderedWorld += this.OnRenderedWorld;

        this.RegisterConsoleCommands(helper);
        this.Monitor.Log("Ecos da Amazônia carregado com sucesso (arquitetura zero-conflito).", LogLevel.Info);
    }

    private void OnGameLaunched(object? sender, GameLaunchedEventArgs e)
    {
        // Register custom tile actions cleanly using Stardew 1.6 native GameLocation.RegisterTileAction
        GameLocation.RegisterTileAction(ModIds.ActionOpenMuseum, (location, args, farmer, tile) =>
        {
            this.museumController.OpenMuseumMenu();
            return true;
        });

        GameLocation.RegisterTileAction(ModIds.ActionInspectGuaranaAltar, (location, args, farmer, tile) =>
        {
            this.museumController.InspectGuaranaAltar();
            return true;
        });

        GameLocation.RegisterTileAction(ModIds.ActionBoatReturn, (location, args, farmer, tile) =>
        {
            this.travelService.OpenTravelMenu();
            return true;
        });

        // Optional Generic Mod Config Menu integration
        var gmcm = this.Helper.ModRegistry.GetApi<IGenericModConfigMenuApi>("spacechase0.GenericModConfigMenu");
        if (gmcm is null)
            return;

        gmcm.Register(
            mod: this.ModManifest,
            reset: () => this.config = new ModConfig(),
            save: () => this.Helper.WriteConfig(this.config)
        );

        gmcm.AddSectionTitle(this.ModManifest, () => this.Helper.Translation.Get("gmcm.section.general"));

        gmcm.AddKeybindList(
            mod: this.ModManifest,
            name: () => this.Helper.Translation.Get("gmcm.hotkey.name"),
            tooltip: () => this.Helper.Translation.Get("gmcm.hotkey.tooltip"),
            getValue: () => this.config.TravelHotkey,
            setValue: val => this.config.TravelHotkey = val
        );

        gmcm.AddNumberOption(
            mod: this.ModManifest,
            name: () => this.Helper.Translation.Get("gmcm.monsters.name"),
            tooltip: () => this.Helper.Translation.Get("gmcm.monsters.tooltip"),
            getValue: () => this.config.DailyForestMonsterCount,
            setValue: val => this.config.DailyForestMonsterCount = val,
            min: 5,
            max: 20,
            interval: 1
        );

        gmcm.AddBoolOption(
            mod: this.ModManifest,
            name: () => this.Helper.Translation.Get("gmcm.mail.name"),
            tooltip: () => this.Helper.Translation.Get("gmcm.mail.tooltip"),
            getValue: () => this.config.AutoDeliverWelcomeMail,
            setValue: val => this.config.AutoDeliverWelcomeMail = val
        );

        gmcm.AddBoolOption(
            mod: this.ModManifest,
            name: () => this.Helper.Translation.Get("gmcm.visuals.name"),
            tooltip: () => this.Helper.Translation.Get("gmcm.visuals.tooltip"),
            getValue: () => this.config.ShowMuseumPedestalVisuals,
            setValue: val => this.config.ShowMuseumPedestalVisuals = val
        );
    }

    private void OnSaveLoaded(object? sender, SaveLoadedEventArgs e)
    {
        this.museumController.ReloadState();
    }

    private void OnDayStarted(object? sender, DayStartedEventArgs e)
    {
        this.museumController.ReloadState();
        this.travelService.EnsureWelcomeMailQueued();
        this.monsterSpawner.RespawnDailyMonsters();
    }

    private void OnUpdateTicked(object? sender, UpdateTickedEventArgs e)
    {
        if (e.IsMultipleOf(15))
            this.monsterSpawner.CheckDefeatedMonstersInForest();
    }

    private void OnNpcListChanged(object? sender, NpcListChangedEventArgs e)
    {
        this.monsterSpawner.HandleRemovedNpcs(e.Location, e.Removed);
    }

    private void OnButtonPressed(object? sender, ButtonPressedEventArgs e)
    {
        if (!Context.IsWorldReady || !Context.IsPlayerFree)
            return;

        if (this.config.TravelHotkey.JustPressed())
        {
            this.travelService.OpenTravelMenu();
            return;
        }

        if (e.Button.IsActionButton())
        {
            if (this.travelService.TryUseBoatWhistle())
            {
                this.Helper.Input.Suppress(e.Button);
                return;
            }

            if (this.museumController.TryUseGuaranaDourado())
            {
                this.Helper.Input.Suppress(e.Button);
                return;
            }
        }
    }

    private void OnRenderedWorld(object? sender, RenderedWorldEventArgs e)
    {
        this.museumController.RenderDonatedPedestals(e.SpriteBatch);
    }

    private void RegisterConsoleCommands(IModHelper helper)
    {
        helper.ConsoleCommands.Add(
            "ecos_status",
            "Mostra status da expansão Ecos da Amazônia (locais, NPCs, monstros e progresso do Mini Museu).",
            (_, _) =>
            {
                if (!Context.IsWorldReady)
                {
                    this.Monitor.Log("Carregue um save primeiro.", LogLevel.Warn);
                    return;
                }

                this.museumController.ReloadState();
                var st = this.museumController.CurrentState;
                GameLocation? forest = Game1.getLocationFromName(ModIds.LocFloresta);
                int monsters = forest?.characters.Count(c => c.modData.ContainsKey(ModIds.ModDataMonsterId)) ?? 0;

                this.Monitor.Log(
                    $"=== Ecos da Amazônia ===\n" +
                    $"Mini Museu: {st.DonatedItemIds.Count}/{MuseumCatalog.TotalRequiredItems} peças | " +
                    $"Conquista Guaraná Dourado: {st.AchievementUnlocked} | Consumido: {st.GuaranaConsumed}\n" +
                    $"Monstros ativos na Floresta da Samaúma: {monsters}",
                    LogLevel.Info
                );
            }
        );

        helper.ConsoleCommands.Add(
            "ecos_warp",
            "Teleporta diretamente para Vila Igarapé (vila), Casa da Memória (museu) ou Floresta da Samaúma (floresta).",
            (_, args) =>
            {
                if (!Context.IsWorldReady)
                {
                    this.Monitor.Log("Carregue um save primeiro.", LogLevel.Warn);
                    return;
                }

                string dest = args.Length > 0 ? args[0].ToLowerInvariant() : "vila";
                switch (dest)
                {
                    case "museu":
                        Game1.warpFarmer(ModIds.LocMiniMuseu, 9, 12, false);
                        break;
                    case "floresta":
                        Game1.warpFarmer(ModIds.LocFloresta, 21, 33, false);
                        break;
                    default:
                        this.travelService.WarpToVilaIgarape();
                        break;
                }
            }
        );

        helper.ConsoleCommands.Add(
            "ecos_give_whistle",
            "Entrega o Apito do Barqueiro no inventário do jogador.",
            (_, _) =>
            {
                if (!Context.IsWorldReady) return;
                Game1.player.addItemByMenuIfNecessary(ItemRegistry.Create(ModIds.QualifiedObject(ModIds.ItemApitoBarqueiro), 1));
                this.Monitor.Log("Apito do Barqueiro entregue!", LogLevel.Info);
            }
        );

        helper.ConsoleCommands.Add(
            "ecos_give_collection",
            "Entrega os 12 itens da coleção da Casa da Memória para testar o Mini Museu e o Guaraná Dourado.",
            (_, _) =>
            {
                if (!Context.IsWorldReady) return;
                foreach (MuseumItemDefinition def in MuseumCatalog.Items)
                    Game1.player.addItemByMenuIfNecessary(ItemRegistry.Create(ModIds.QualifiedObject(def.ItemId), 1));
                this.Monitor.Log("Os 12 itens do Mini Museu foram adicionados ao inventário.", LogLevel.Info);
            }
        );

        helper.ConsoleCommands.Add(
            "ecos_respawn_monsters",
            "Regera os monstros amazônicos na Floresta da Samaúma imediatamente.",
            (_, _) =>
            {
                if (!Context.IsWorldReady) return;
                int count = this.monsterSpawner.RespawnDailyMonsters();
                this.Monitor.Log($"{count} monstros amazônicos gerados na Floresta da Samaúma.", LogLevel.Info);
            }
        );
    }
}

using EcosDaAmazonia.Core;
using StardewModdingAPI;
using StardewValley;

namespace EcosDaAmazonia.Services;

/// <summary>
/// Zero-conflict travel controller between Pelican Town and Vila Igarapé.
/// Never edits any vanilla map; uses Mestre Benedito's whistle, hotkey, and canoe pier action.
/// </summary>
public sealed class TravelService
{
    private readonly IModHelper helper;
    private readonly IMonitor monitor;
    private readonly Func<ModConfig> getConfig;

    private static readonly HashSet<string> AmazonianLocations = new(StringComparer.Ordinal)
    {
        ModIds.LocVilaIgarape,
        ModIds.LocMiniMuseu,
        ModIds.LocFloresta,
        ModIds.LocCasaIara,
        ModIds.LocCasaCaua,
        ModIds.LocCasaTaina,
        ModIds.LocCasaBenedito,
        ModIds.LocCasaJurema
    };

    public TravelService(IModHelper helper, IMonitor monitor, Func<ModConfig> getConfig)
    {
        this.helper = helper;
        this.monitor = monitor;
        this.getConfig = getConfig;
    }

    public void EnsureWelcomeMailQueued()
    {
        if (!Context.IsWorldReady || !this.getConfig().AutoDeliverWelcomeMail)
            return;

        if (!Game1.player.mailReceived.Contains(ModIds.MailBoasVindas)
            && !Game1.player.mailbox.Contains(ModIds.MailBoasVindas))
        {
            Game1.player.mailbox.Add(ModIds.MailBoasVindas);
            this.monitor.Log("[Ecos da Amazônia] Carta de boas-vindas do Mestre Benedito entregue na caixa de correio.", LogLevel.Trace);
        }
    }

    public bool TryUseBoatWhistle()
    {
        Item? active = Game1.player.ActiveObject;
        if (active is null || MuseumCatalog.NormalizeItemId(active.QualifiedItemId) != ModIds.ItemApitoBarqueiro)
            return false;

        this.OpenTravelMenu();
        return true;
    }

    public void OpenTravelMenu()
    {
        if (!Context.IsPlayerFree || Game1.currentLocation is null)
            return;

        bool inAmazonia = AmazonianLocations.Contains(Game1.currentLocation.Name);
        if (!inAmazonia)
        {
            var responses = new[]
            {
                new Response("vila", this.helper.Translation.Get("travel.choice.vila")),
                new Response("cancel", this.helper.Translation.Get("travel.choice.cancel"))
            };
            Game1.currentLocation.createQuestionDialogue(
                this.helper.Translation.Get("travel.prompt.to_amazonia"),
                responses,
                this.OnTravelChoice
            );
        }
        else
        {
            var responses = new[]
            {
                new Response("beach", this.helper.Translation.Get("travel.choice.beach")),
                new Response("farm", this.helper.Translation.Get("travel.choice.farm")),
                new Response("vila", this.helper.Translation.Get("travel.choice.vila")),
                new Response("cancel", this.helper.Translation.Get("travel.choice.cancel"))
            };
            Game1.currentLocation.createQuestionDialogue(
                this.helper.Translation.Get("travel.prompt.from_amazonia"),
                responses,
                this.OnTravelChoice
            );
        }
    }

    private void OnTravelChoice(Farmer who, string choiceKey)
    {
        switch (choiceKey)
        {
            case "vila":
                this.WarpToVilaIgarape();
                break;
            case "beach":
                Game1.playSound("waterSlosh");
                Game1.warpFarmer("Beach", 20, 6, false);
                break;
            case "farm":
                Game1.playSound("waterSlosh");
                Game1.warpFarmer("Farm", 64, 15, false);
                break;
        }
    }

    public void WarpToVilaIgarape()
    {
        Game1.playSound("waterSlosh");
        Game1.warpFarmer(ModIds.LocVilaIgarape, 17, 21, false);
        this.OnDiscoveredVilaIgarape();
    }

    public void OnDiscoveredVilaIgarape()
    {
        // Trigger additive ConversationTopic across all 11 vanilla NPCs!
        string topicKey = ModIds.Prefix + "TopicVilaDescoberta";
        if (!Game1.player.activeDialogueEvents.ContainsKey(topicKey))
            Game1.player.activeDialogueEvents[topicKey] = 14;

        // Offer starter monster-drop quests automatically on first visit if not already active
        string firstQuest = ModIds.Prefix + "QuestQuitina";
        if (!Game1.player.hasQuest(firstQuest) && !Game1.player.modData.ContainsKey(firstQuest + "_Offered"))
        {
            Game1.player.modData[firstQuest + "_Offered"] = "true";
            Game1.player.addQuest(firstQuest);
        }
    }
}

"""Pydantic models for the Clash of Clans API.

The core ``Player`` and ``Clan`` shapes follow the official documentation as
summarised in the community model reference. Models without an explicit field
table (for example ``PlayerLegendStatistics`` and ``ClanCapital``) declare the
commonly returned fields as optional.
"""

from typing import Any

from pydantic import Field

from . import IconUrls, ItemList, PagedList, SupercellModel

__all__ = [
    "BattleLog",
    "BattleLogAttack",
    "BattleLogEntry",
    "BuilderBaseClanRanking",
    "BuilderBaseClanRankingList",
    "BuilderBaseLeague",
    "BuilderBaseLeagueList",
    "BuilderBasePlayerRanking",
    "BuilderBasePlayerRankingList",
    "CapitalClanRanking",
    "CapitalClanRankingList",
    "CapitalDistrict",
    "CapitalLeague",
    "CapitalLeagueList",
    "CapitalRaidSeason",
    "CapitalRaidSeasonList",
    "Clan",
    "ClanCapital",
    "ClanMember",
    "ClanMemberList",
    "ClanRanking",
    "ClanRankingList",
    "ClanSearchResult",
    "CurrentWar",
    "GoldPassSeason",
    "Label",
    "LabelList",
    "Language",
    "League",
    "LeagueGroup",
    "LeagueGroupClan",
    "LeagueGroupMember",
    "LeagueGroupRound",
    "LeagueHistory",
    "LeagueHistorySeason",
    "LeagueList",
    "LeagueSeason",
    "LeagueSeasonList",
    "LeagueSeasonRankingList",
    "LeagueTier",
    "LeagueTierList",
    "LegendSeason",
    "Location",
    "LocationList",
    "Player",
    "PlayerAchievementProgress",
    "PlayerClan",
    "PlayerHouse",
    "PlayerHouseElement",
    "PlayerItemLevel",
    "PlayerLegendStatistics",
    "PlayerRanking",
    "PlayerRankingList",
    "VerifyTokenResponse",
    "WarAttack",
    "WarClan",
    "WarLeague",
    "WarLeagueList",
    "WarLeagueWar",
    "WarLog",
    "WarLogClan",
    "WarLogEntry",
    "WarMember",
]


class Location(SupercellModel):
    """Location reference.

    Attributes:
        id: Location identifier.
        name: Location display name.
        is_country: Whether the location represents a country.
        country_code: ISO country code for country locations.
    """

    id: int
    name: str
    is_country: bool | None = None
    country_code: str | None = None


class Language(SupercellModel):
    """Chat language reference.

    Attributes:
        id: Language identifier.
        name: Language display name.
    """

    id: int | None = None
    name: str | None = None


class League(SupercellModel):
    """Generic league reference.

    The same shape is reused for war, capital, builder base and regular
    leagues; ``name`` is the localised display name.

    Attributes:
        id: League identifier.
        name: League display name.
        icon_urls: Optional icon URL set.
    """

    id: int | None = None
    name: str | None = None
    icon_urls: IconUrls | None = None


class LeagueTier(League):
    """League tier reference (has the same shape as :class:`League`)."""


class BuilderBaseLeague(League):
    """Builder base league reference (same shape as :class:`League`)."""


class WarLeague(League):
    """Clan war league reference (same shape as :class:`League`)."""


class CapitalLeague(League):
    """Clan capital league reference (same shape as :class:`League`)."""


class Label(SupercellModel):
    """Clan or player label reference.

    Attributes:
        id: Label identifier.
        name: Label display name.
    """

    id: int | None = None
    name: str | None = None


class PlayerClan(SupercellModel):
    """Clan reference embedded in a player profile.

    The reference document does not enumerate the fields of this model, so
    only the identifiers and clan level are declared.

    Attributes:
        tag: Clan tag.
        name: Clan name.
        badge_id: Clan badge identifier.
        clan_level: Clan level.
    """

    tag: str
    name: str
    badge_id: int | None = None
    clan_level: int | None = None


class LegendSeason(SupercellModel):
    """Legend league season standing.

    Attributes:
        id: Season identifier.
        rank: Final rank.
        trophies: Final trophy count.
    """

    id: int | None = None
    rank: int | None = None
    trophies: int | None = None


class PlayerLegendStatistics(SupercellModel):
    """Player legend league statistics.

    The reference document mentions this model without a field table; the
    commonly returned fields are declared as optional.

    Attributes:
        legend_trophies: Legend trophies.
        best_trophies: Best legend trophies.
        current_season: Current season standing.
        previous_season: Previous season standing.
        best_season: Best season standing.
    """

    legend_trophies: int | None = None
    best_trophies: int | None = None
    current_season: LegendSeason | None = None
    previous_season: LegendSeason | None = None
    best_season: LegendSeason | None = None


class PlayerItemLevel(SupercellModel):
    """Level of a troop, hero, hero equipment item or spell.

    Attributes:
        name: Item name.
        level: Current level.
        max_level: Maximum level.
        village: Village the item belongs to (``home`` or ``builderBase``).
    """

    name: str | None = None
    level: int | None = None
    max_level: int | None = None
    village: str | None = None


class PlayerAchievementProgress(SupercellModel):
    """Achievement progress of a player.

    Attributes:
        name: Achievement name.
        stars: Stars earned.
        value: Current progress value.
        target: Target progress value.
        completion_info: Completion description.
        village: Village the achievement belongs to.
    """

    name: str | None = None
    stars: int | None = None
    value: int | None = None
    target: int | None = None
    completion_info: str | None = None
    village: str | None = None


class PlayerHouseElement(SupercellModel):
    """Single decoration of the player house.

    Attributes:
        id: Decoration identifier.
        type: Decoration slot type (``GROUND``, ``ROOF``, ``FOOT`` or
            ``DECO``).
    """

    id: int | None = None
    type: str | None = None


class PlayerHouse(SupercellModel):
    """Player house decoration set.

    Attributes:
        elements: Placed house decorations.
    """

    elements: list[PlayerHouseElement] = Field(default_factory=list)


class Player(SupercellModel):
    """Player profile returned by ``GET /players/{playerTag}``.

    Attributes:
        tag: Player tag.
        name: Player name.
        exp_level: Experience level.
        trophies: Current trophies.
        best_trophies: Highest trophies.
        donations: Troops donated.
        donations_received: Troops received.
        clan: Current clan, or ``None`` if the player is clanless.
        league: Current league.
        league_tier: Current league tier.
        builder_base_league: Current builder base league.
        role: Role in the clan (string enum).
        war_preference: War preference (string enum).
        attack_wins: Multiplayer attack wins.
        defense_wins: Multiplayer defence wins.
        town_hall_level: Town hall level.
        town_hall_weapon_level: Town hall weapon level.
        builder_hall_level: Builder hall level.
        builder_base_trophies: Builder base trophies.
        best_builder_base_trophies: Best builder base trophies.
        war_stars: Total war stars.
        legend_statistics: Legend league statistics.
        troops: Troop levels.
        heroes: Hero levels.
        hero_equipment: Hero equipment levels.
        spells: Spell levels.
        labels: Player labels.
        achievements: Achievement progress.
        clan_capital_contributions: Clan capital contributions.
        player_house: Player house decorations.
        current_league_group_tag: Current war league group tag.
        current_league_season_id: Current war league season identifier.
        previous_league_group_tag: Previous war league group tag.
        previous_league_season_id: Previous war league season identifier.
    """

    tag: str
    name: str
    exp_level: int
    trophies: int
    best_trophies: int
    donations: int
    donations_received: int
    clan: PlayerClan | None = None
    league: League | None = None
    league_tier: LeagueTier | None = None
    builder_base_league: BuilderBaseLeague | None = None
    role: str | None = None
    war_preference: str | None = None
    attack_wins: int | None = None
    defense_wins: int | None = None
    town_hall_level: int | None = None
    town_hall_weapon_level: int | None = None
    builder_hall_level: int | None = None
    builder_base_trophies: int | None = None
    best_builder_base_trophies: int | None = None
    war_stars: int | None = None
    legend_statistics: PlayerLegendStatistics | None = None
    troops: list[PlayerItemLevel] = Field(default_factory=list)
    heroes: list[PlayerItemLevel] = Field(default_factory=list)
    hero_equipment: list[PlayerItemLevel] = Field(default_factory=list)
    spells: list[PlayerItemLevel] = Field(default_factory=list)
    labels: list[Label] = Field(default_factory=list)
    achievements: list[PlayerAchievementProgress] = Field(default_factory=list)
    clan_capital_contributions: int | None = None
    player_house: PlayerHouse | None = None
    current_league_group_tag: str | None = None
    current_league_season_id: int | None = None
    previous_league_group_tag: str | None = None
    previous_league_season_id: int | None = None


class CapitalDistrict(SupercellModel):
    """Clan capital district.

    Attributes:
        id: District identifier.
        name: District name.
        district_hall_level: District hall level.
    """

    id: int | None = None
    name: str | None = None
    district_hall_level: int | None = None


class ClanCapital(SupercellModel):
    """Clan capital summary.

    The reference document mentions this model without a field table; the
    commonly returned fields are declared as optional.

    Attributes:
        capital_hall_level: Capital hall level.
        districts: Capital districts.
    """

    capital_hall_level: int | None = None
    districts: list[CapitalDistrict] = Field(default_factory=list)


class ClanMember(SupercellModel):
    """Clan member entry.

    Attributes:
        tag: Player tag.
        name: Player name.
        role: Role in the clan (string enum).
        town_hall_level: Town hall level.
        exp_level: Experience level.
        league: Current league.
        league_tier: Current league tier.
        builder_base_league: Current builder base league.
        clan_rank: Current rank in the clan.
        previous_clan_rank: Previous rank in the clan.
        donations: Troops donated.
        donations_received: Troops received.
        trophies: Trophy count.
        builder_base_trophies: Builder base trophies.
        player_house: Player house decorations.
    """

    tag: str
    name: str
    role: str
    town_hall_level: int
    exp_level: int
    league: League
    league_tier: LeagueTier
    builder_base_league: BuilderBaseLeague
    clan_rank: int
    previous_clan_rank: int
    donations: int
    donations_received: int
    trophies: int
    builder_base_trophies: int
    player_house: PlayerHouse


class Clan(SupercellModel):
    """Clan details returned by ``GET /clans/{clanTag}``.

    Attributes:
        tag: Clan tag.
        name: Clan name.
        type: Clan type (string enum).
        description: Clan description.
        location: Clan location.
        chat_language: Clan chat language.
        members: Number of clan members.
        member_list: Clan members.
        clan_level: Clan level.
        clan_points: Clan trophies.
        clan_builder_base_points: Builder base clan trophies.
        clan_capital_points: Clan capital points.
        required_trophies: Required trophies to join.
        required_builder_base_trophies: Required builder base trophies to join.
        required_townhall_level: Required town hall level to join.
        war_frequency: War frequency (string enum).
        war_win_streak: Current war win streak.
        war_wins: Total war wins.
        war_ties: Total war ties.
        war_losses: Total war losses.
        is_war_log_public: Whether the war log is public.
        is_family_friendly: Whether the clan is family friendly.
        war_league: Clan war league.
        capital_league: Clan capital league.
        clan_capital: Clan capital summary.
        labels: Clan labels.
        badge_urls: Clan badge URLs.
    """

    tag: str
    name: str
    type: str
    description: str | None = None
    location: Location | None = None
    chat_language: Language | None = None
    members: int | None = None
    member_list: list[ClanMember] = Field(default_factory=list)
    clan_level: int | None = None
    clan_points: int | None = None
    clan_builder_base_points: int | None = None
    clan_capital_points: int | None = None
    required_trophies: int | None = None
    required_builder_base_trophies: int | None = None
    required_townhall_level: int | None = None
    war_frequency: str | None = None
    war_win_streak: int | None = None
    war_wins: int | None = None
    war_ties: int | None = None
    war_losses: int | None = None
    is_war_log_public: bool | None = None
    is_family_friendly: bool | None = None
    war_league: WarLeague | None = None
    capital_league: CapitalLeague | None = None
    clan_capital: ClanCapital | None = None
    labels: list[Label] = Field(default_factory=list)
    badge_urls: IconUrls | None = None


class ClanMemberList(PagedList[ClanMember]):
    """Paginated list of clan members."""


class ClanSearchResult(PagedList[Clan]):
    """Paginated result of a clan search."""


class WarAttack(SupercellModel):
    """Single attack inside a clan war.

    Attributes:
        attacker_tag: Player tag of the attacker.
        defender_tag: Player tag of the defender.
        stars: Stars earned by the attack.
        destruction_percentage: Destroyed percentage of the opponent base.
        order: Order of the attack within the war.
        duration: Attack duration in seconds.
    """

    attacker_tag: str | None = None
    defender_tag: str | None = None
    stars: int | None = None
    destruction_percentage: float | None = None
    order: int | None = None
    duration: int | None = None


class WarMember(SupercellModel):
    """Participant entry inside a clan war roster.

    Attributes:
        tag: Player tag.
        name: Player name.
        town_hall_level: Town hall level.
        map_position: Position on the war map.
        opponent_attacks: Number of attacks received from the opponent.
        best_opponent_attack: Best attack received, if any.
        attacks: Attacks made by this member.
    """

    tag: str | None = None
    name: str | None = None
    town_hall_level: int | None = None
    map_position: int | None = None
    opponent_attacks: int | None = None
    best_opponent_attack: WarAttack | None = None
    attacks: list[WarAttack] = Field(default_factory=list)


class WarClan(SupercellModel):
    """Clan side in a current war or war league war.

    Attributes:
        tag: Clan tag.
        name: Clan name.
        badge_urls: Clan badge URLs.
        clan_level: Clan level.
        attacks: Attacks used by the clan.
        stars: Stars earned by the clan.
        destruction_percentage: Total destruction percentage.
        members: War roster.
    """

    tag: str | None = None
    name: str | None = None
    badge_urls: IconUrls | None = None
    clan_level: int | None = None
    attacks: int | None = None
    stars: int | None = None
    destruction_percentage: float | None = None
    members: list[WarMember] = Field(default_factory=list)


class CurrentWar(SupercellModel):
    """Current clan war returned by ``GET /clans/{clanTag}/currentwar``.

    Attributes:
        state: War state (for example ``preparation`` or ``inWar``).
        team_size: Number of members per side.
        attacks_per_member: Attacks available to each member.
        preparation_start_time: Preparation phase start timestamp.
        start_time: War start timestamp.
        end_time: War end timestamp.
        clan: Requested clan's side.
        opponent: Opponent clan's side.
        war_type: War type when returned by war league endpoints.
        tag: War tag when returned by the war league endpoint.
    """

    state: str | None = None
    team_size: int | None = None
    attacks_per_member: int | None = None
    preparation_start_time: str | None = None
    start_time: str | None = None
    end_time: str | None = None
    clan: WarClan | None = None
    opponent: WarClan | None = None
    war_type: str | None = None
    tag: str | None = None


#: War league wars have the same shape as the current war payload.
WarLeagueWar = CurrentWar


class WarLogClan(SupercellModel):
    """Clan summary inside a war log entry.

    Attributes:
        tag: Clan tag.
        name: Clan name.
        badge_urls: Clan badge URLs.
        clan_level: Clan level.
        attacks: Attacks used.
        stars: Stars earned.
        destruction_percentage: Total destruction percentage.
        exp_earned: Experience earned from the war.
    """

    tag: str | None = None
    name: str | None = None
    badge_urls: IconUrls | None = None
    clan_level: int | None = None
    attacks: int | None = None
    stars: int | None = None
    destruction_percentage: float | None = None
    exp_earned: int | None = None


class WarLogEntry(SupercellModel):
    """Historical clan war entry.

    Attributes:
        result: War result (``win``, ``lose`` or ``tie``).
        end_time: War end timestamp.
        team_size: Number of members per side.
        attacks_per_member: Attacks available to each member.
        type: War type.
        opponent: Opponent clan summary.
        clan: Requested clan summary.
    """

    result: str | None = None
    end_time: str | None = None
    team_size: int | None = None
    attacks_per_member: int | None = None
    type: str | None = None
    opponent: WarLogClan | None = None
    clan: WarLogClan | None = None


class WarLog(PagedList[WarLogEntry]):
    """Paginated clan war history."""


class LeagueGroupMember(SupercellModel):
    """Member of a clan participating in a war league group.

    Attributes:
        tag: Player tag.
        name: Player name.
        town_hall_level: Town hall level.
    """

    tag: str | None = None
    name: str | None = None
    town_hall_level: int | None = None


class LeagueGroupClan(SupercellModel):
    """Clan participating in a war league group.

    Attributes:
        tag: Clan tag.
        name: Clan name.
        clan_level: Clan level.
        badge_urls: Clan badge URLs.
        members: Participating members.
    """

    tag: str | None = None
    name: str | None = None
    clan_level: int | None = None
    badge_urls: IconUrls | None = None
    members: list[LeagueGroupMember] = Field(default_factory=list)


class LeagueGroupRound(SupercellModel):
    """One round of a war league group.

    Attributes:
        war_tags: War tags for the battles in this round.
    """

    war_tags: list[str] = Field(default_factory=list)


class LeagueGroup(SupercellModel):
    """War league group returned by the league group endpoints.

    Attributes:
        state: Group state.
        season: League season identifier.
        clans: Clans in the group.
        rounds: Group rounds and their war tags.
    """

    state: str | None = None
    season: str | None = None
    clans: list[LeagueGroupClan] = Field(default_factory=list)
    rounds: list[LeagueGroupRound] = Field(default_factory=list)


class CapitalRaidSeason(SupercellModel):
    """Clan capital raid season entry.

    The community reference only lists the endpoint for this payload, so the
    less common nested collections are kept as decoded dictionaries.

    Attributes:
        state: Raid season state.
        start_time: Raid start timestamp.
        end_time: Raid end timestamp.
        capital_total_loot: Total capital loot collected.
        raids_completed: Number of completed raids.
        offensive_reward_claimed: Whether the offensive reward was claimed.
        defensive_reward_claimed: Whether the defensive reward was claimed.
        clan: Clan summary, if returned.
        attack_log: Attack log entries.
        defense_log: Defense log entries.
        members: Participant entries.
        districts: District entries.
    """

    state: str | None = None
    start_time: str | None = None
    end_time: str | None = None
    capital_total_loot: int | None = None
    raids_completed: int | None = None
    offensive_reward_claimed: bool | None = None
    defensive_reward_claimed: bool | None = None
    clan: dict[str, Any] | None = None
    attack_log: list[dict[str, Any]] = Field(default_factory=list)
    defense_log: list[dict[str, Any]] = Field(default_factory=list)
    members: list[dict[str, Any]] = Field(default_factory=list)
    districts: list[dict[str, Any]] = Field(default_factory=list)


class CapitalRaidSeasonList(PagedList[CapitalRaidSeason]):
    """Paginated list of clan capital raid seasons."""


class BattleLogAttack(SupercellModel):
    """Attack or defense record in a player's battle log.

    Attributes:
        attacker_tag: Attacker player tag.
        defender_tag: Defender player tag.
        stars: Stars earned.
        destruction_percentage: Destroyed percentage.
        order: Attack order.
        duration: Attack duration in seconds.
    """

    attacker_tag: str | None = None
    defender_tag: str | None = None
    stars: int | None = None
    destruction_percentage: float | None = None
    order: int | None = None
    duration: int | None = None


class BattleLogEntry(SupercellModel):
    """Single entry of a player's battle log.

    Attributes:
        battle_type: Battle type (for example ``legend`` or ``home``).
        attack: Attack details, if any.
        defense: Defense details, if any.
        army_share: Army composition used in the battle.
    """

    battle_type: str | None = None
    attack: BattleLogAttack | None = None
    defense: BattleLogAttack | None = None
    army_share: list[dict[str, Any]] = Field(default_factory=list)


class BattleLog(PagedList[BattleLogEntry]):
    """Paginated player battle log."""


class LeagueHistorySeason(SupercellModel):
    """One season of a player's league history.

    Attributes:
        season_id: Season identifier.
        rank: Final rank in the season.
        trophies: Trophies at the end of the season.
        league_tier: League tier reached in the season.
        id: Optional alternate season identifier.
    """

    season_id: int | None = None
    rank: int | None = None
    trophies: int | None = None
    league_tier: LeagueTier | None = None
    id: str | None = None


class LeagueHistory(PagedList[LeagueHistorySeason]):
    """Paginated league history of a player."""


class VerifyTokenResponse(SupercellModel):
    """Response of the player token verification endpoint.

    Attributes:
        tag: Player tag.
        token: Verified token.
        status: Verification status reported by the API.
    """

    tag: str | None = None
    token: str | None = None
    status: str | None = None


class LeagueSeason(SupercellModel):
    """League season metadata.

    Attributes:
        id: Season identifier.
        name: Optional season display name.
    """

    id: str | int
    name: str | None = None


class LeagueSeasonList(ItemList[LeagueSeason]):
    """List of seasons for a league."""


class LeagueList(ItemList[League]):
    """List of leagues."""


class LeagueTierList(ItemList[LeagueTier]):
    """List of league tiers."""


class CapitalLeagueList(ItemList[CapitalLeague]):
    """List of clan capital leagues."""


class BuilderBaseLeagueList(ItemList[BuilderBaseLeague]):
    """List of builder base leagues."""


class WarLeagueList(ItemList[WarLeague]):
    """List of clan war leagues."""


class LocationList(ItemList[Location]):
    """List of locations."""


class LabelList(ItemList[Label]):
    """List of player or clan labels."""


class GoldPassSeason(SupercellModel):
    """Current gold pass season.

    Attributes:
        start_time: Season start timestamp.
        end_time: Season end timestamp.
    """

    start_time: str | None = None
    end_time: str | None = None


class ClanRanking(SupercellModel):
    """Clan entry in a location clan ranking.

    Attributes:
        tag: Clan tag.
        name: Clan name.
        rank: Current rank.
        previous_rank: Previous rank.
        location: Clan location.
        clan_points: Clan points (trophies).
        clan_level: Clan level.
        badge_urls: Clan badge URLs.
        members: Number of clan members.
    """

    tag: str
    name: str
    rank: int | None = None
    previous_rank: int | None = None
    location: Location | None = None
    clan_points: int | None = None
    clan_level: int | None = None
    badge_urls: IconUrls | None = None
    members: int | None = None


class PlayerRanking(SupercellModel):
    """Player entry in a location or league season ranking.

    Attributes:
        tag: Player tag.
        name: Player name.
        exp_level: Experience level.
        rank: Current rank.
        previous_rank: Previous rank.
        trophies: Trophy count.
        league: Current league.
        clan: Player clan, if any.
        attack_wins: Multiplayer attack wins.
        defense_wins: Multiplayer defence wins.
        builder_base_trophies: Builder base trophies.
        clan_points: Clan points, if returned by a league ranking.
    """

    tag: str
    name: str
    exp_level: int | None = None
    rank: int | None = None
    previous_rank: int | None = None
    trophies: int | None = None
    league: League | None = None
    clan: PlayerClan | None = None
    attack_wins: int | None = None
    defense_wins: int | None = None
    builder_base_trophies: int | None = None
    clan_points: int | None = None


class ClanRankingList(PagedList[ClanRanking]):
    """Paginated list of ranked clans."""


class PlayerRankingList(PagedList[PlayerRanking]):
    """Paginated list of ranked players."""


class BuilderBaseClanRanking(ClanRanking):
    """Clan entry in a builder base clan ranking."""


class BuilderBasePlayerRanking(PlayerRanking):
    """Player entry in a builder base player ranking."""


class CapitalClanRanking(ClanRanking):
    """Clan entry in a clan capital ranking."""


class BuilderBaseClanRankingList(PagedList[BuilderBaseClanRanking]):
    """Paginated list of ranked builder base clans."""


class BuilderBasePlayerRankingList(PagedList[BuilderBasePlayerRanking]):
    """Paginated list of ranked builder base players."""


class CapitalClanRankingList(PagedList[CapitalClanRanking]):
    """Paginated list of ranked clan capital clans."""


class LeagueSeasonRankingList(PagedList[PlayerRanking]):
    """Paginated rankings for a league season."""

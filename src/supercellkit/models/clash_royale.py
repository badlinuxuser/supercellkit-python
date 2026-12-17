"""Pydantic models for the Clash Royale API.

Shapes follow the community-maintained Clash Royale API schema. JSON field
names are camelCase; Python attributes are snake_case and are populated from
the camelCase aliases automatically.
"""

from pydantic import Field

from . import IconUrls, PagedList, SupercellModel

__all__ = [
    "Arena",
    "BattleLogEntry",
    "BattleLogTeam",
    "Card",
    "CardList",
    "Chest",
    "ChestList",
    "Clan",
    "ClanBase",
    "ClanMember",
    "ClanMemberList",
    "ClanRanked",
    "ClanRankingList",
    "ClanSearchItem",
    "ClanSearchResult",
    "ClanWarRanked",
    "ClanWarsRankingList",
    "GameMode",
    "Location",
    "LocationList",
    "PlayerAchievement",
    "PlayerBadge",
    "PlayerDetail",
    "PlayerLeagueStatistics",
    "PlayerRanked",
    "PlayerRankingList",
    "RiverRace",
    "RiverRaceClan",
    "RiverRaceClanParticipant",
    "RiverRaceLog",
    "RiverRaceLogEntry",
    "SeasonStatistics",
    "Tournament",
    "TournamentDetail",
    "TournamentPlayer",
    "TournamentSearchResult",
    "War",
    "WarClan",
    "WarCurrent",
    "WarLog",
    "WarParticipant",
    "WarStandingClan",
]


class Arena(SupercellModel):
    """Clash Royale arena reference.

    Attributes:
        id: Arena identifier.
        name: Arena display name.
    """

    id: int
    name: str


class GameMode(SupercellModel):
    """Game mode reference.

    Attributes:
        id: Game mode identifier.
        name: Game mode display name.
    """

    id: int
    name: str


class Location(SupercellModel):
    """Location (country or global) reference.

    Attributes:
        id: Location identifier.
        name: Location display name.
        is_country: Whether the location represents a country.
        country_code: ISO country code, if the location is a country.
    """

    id: int
    name: str
    is_country: bool
    country_code: str | None = None


class ClanBase(SupercellModel):
    """Trimmed clan shape embedded in player, tournament and battle models.

    Attributes:
        tag: Clan tag.
        name: Clan name.
        badge_id: Clan badge identifier.
    """

    tag: str
    name: str
    badge_id: int


class ClanMember(SupercellModel):
    """Clan member entry.

    Attributes:
        tag: Player tag.
        name: Player name.
        exp_level: Experience level.
        trophies: Current trophy count.
        arena: Current arena.
        role: Role within the clan.
        last_seen: Last activity timestamp.
        clan_rank: Current rank in the clan.
        previous_clan_rank: Previous rank in the clan.
        donations: Cards donated this week.
        donations_received: Cards received this week.
        clan_chest_points: Clan chest points contributed.
    """

    tag: str
    name: str
    exp_level: int
    trophies: int
    arena: Arena
    role: str
    last_seen: str
    clan_rank: int
    previous_clan_rank: int
    donations: int
    donations_received: int
    clan_chest_points: int


class Clan(SupercellModel):
    """Full clan details returned by ``GET /clans/{clanTag}``.

    Attributes:
        tag: Clan tag.
        name: Clan name.
        badge_id: Clan badge identifier.
        type: Clan type (for example ``open`` or ``inviteOnly``).
        clan_score: Current clan score.
        required_trophies: Trophies required to join.
        donations_per_week: Weekly donation capacity.
        clan_war_trophies: Clan war trophies.
        clan_chest_level: Clan chest level.
        clan_chest_max_level: Maximum clan chest level.
        members: Number of clan members.
        location: Clan location.
        description: Clan description.
        clan_chest_status: Clan chest status.
        clan_chest_points: Clan chest points.
        member_list: Members of the clan.
    """

    tag: str
    name: str
    badge_id: int
    type: str
    clan_score: int
    required_trophies: int
    donations_per_week: int
    clan_war_trophies: int
    clan_chest_level: int
    clan_chest_max_level: int
    members: int
    location: Location
    description: str
    clan_chest_status: str
    clan_chest_points: int
    member_list: list[ClanMember]


class ClanSearchItem(SupercellModel):
    """Clan entry returned by clan search.

    Search results are lighter than a full :class:`Clan`: the API may omit
    fields such as ``description`` or ``memberList``, so those fields are
    optional here.

    Attributes:
        tag: Clan tag.
        name: Clan name.
        type: Clan type (for example ``open`` or ``inviteOnly``).
        location: Clan location.
        badge_id: Clan badge identifier.
        clan_score: Current clan score.
        members: Number of clan members.
        required_trophies: Trophies required to join.
        donations_per_week: Weekly donation capacity.
        clan_chest_level: Clan chest level.
        clan_chest_max_level: Maximum clan chest level.
        clan_chest_status: Clan chest status.
    """

    tag: str
    name: str
    type: str | None = None
    location: Location | None = None
    badge_id: int | None = None
    clan_score: int | None = None
    members: int | None = None
    required_trophies: int | None = None
    donations_per_week: int | None = None
    clan_chest_level: int | None = None
    clan_chest_max_level: int | None = None
    clan_chest_status: str | None = None


class Card(SupercellModel):
    """Card ownership entry.

    Attributes:
        name: Card name.
        id: Card identifier.
        level: Current card level.
        count: Number of cards owned.
        max_level: Maximum card level.
        icon_urls: URLs of the card icon.
    """

    name: str
    id: int
    level: int
    count: int
    max_level: int
    icon_urls: IconUrls


class SeasonStatistics(SupercellModel):
    """League season statistics.

    Attributes:
        id: Season identifier.
        trophies: Trophies at the end of the season.
        best_trophies: Best trophies reached in the season.
    """

    id: str
    trophies: int
    best_trophies: int


class PlayerLeagueStatistics(SupercellModel):
    """Player league statistics across seasons.

    Attributes:
        current_season: Statistics for the current season.
        previous_season: Statistics for the previous season.
        best_season: Statistics for the best season.
    """

    current_season: SeasonStatistics | None = None
    previous_season: SeasonStatistics | None = None
    best_season: SeasonStatistics | None = None


class PlayerAchievement(SupercellModel):
    """Player achievement entry.

    Attributes:
        name: Achievement name.
        stars: Stars earned.
        value: Current progress value.
        target: Target progress value.
        info: Achievement description.
    """

    name: str
    stars: int
    value: int
    target: int
    info: str


class PlayerBadge(SupercellModel):
    """Player badge entry.

    Attributes:
        name: Badge name.
        level: Current badge level.
        max_level: Maximum badge level.
        progress: Progress toward the next level.
    """

    name: str
    level: int
    max_level: int
    progress: int


class PlayerDetail(SupercellModel):
    """Detailed player profile returned by ``GET /players/{playerTag}``.

    Attributes:
        tag: Player tag.
        name: Player name.
        exp_level: Experience level.
        trophies: Current trophy count.
        best_trophies: Highest trophy count.
        arena: Current arena.
        wins: Number of wins.
        losses: Number of losses.
        battle_count: Total battles played.
        three_crown_wins: Wins with three crowns.
        challenge_cards_won: Cards won in challenges.
        challenge_max_wins: Maximum wins in a challenge.
        tournament_cards_won: Cards won in tournaments.
        tournament_battle_count: Battles played in tournaments.
        role: Role in the current clan.
        donations: Cards donated.
        donations_received: Cards received.
        total_donations: Total cards donated.
        war_day_wins: Clan war day wins.
        clan_cards_collected: Cards collected for the clan.
        clan: Current clan, or ``None`` if the player is clanless.
        league_statistics: League season statistics.
        achievements: Player achievements.
        badges: Player badges.
        cards: Owned cards.
        current_favourite_card: Current favourite card.
        star_points: Star points balance.
    """

    tag: str
    name: str
    exp_level: int
    trophies: int
    best_trophies: int
    arena: Arena
    wins: int
    losses: int
    battle_count: int
    three_crown_wins: int
    challenge_cards_won: int
    challenge_max_wins: int
    tournament_cards_won: int
    tournament_battle_count: int
    role: str
    donations: int
    donations_received: int
    total_donations: int
    war_day_wins: int
    clan_cards_collected: int
    clan: ClanBase | None = None
    league_statistics: PlayerLeagueStatistics
    achievements: list[PlayerAchievement]
    badges: list[PlayerBadge]
    cards: list[Card]
    current_favourite_card: Card
    star_points: int


class Tournament(SupercellModel):
    """Open tournament summary.

    Attributes:
        tag: Tournament tag.
        type: Tournament type.
        status: Tournament status.
        level_cap: Level cap for participants.
        first_place_card_prize: Cards awarded to the winner.
        creator_tag: Tag of the tournament creator.
        name: Tournament name.
        description: Tournament description.
        capacity: Current number of participants.
        max_capacity: Maximum number of participants.
        preparation_duration: Preparation duration in seconds.
        duration: Tournament duration in seconds.
        created_time: Creation timestamp.
        game_mode: Tournament game mode.
    """

    tag: str
    type: str
    status: str
    level_cap: int
    first_place_card_prize: int
    creator_tag: str
    name: str
    description: str
    capacity: int
    max_capacity: int
    preparation_duration: int
    duration: int
    created_time: str
    game_mode: GameMode


class TournamentPlayer(SupercellModel):
    """Participant of a tournament.

    Attributes:
        tag: Player tag.
        name: Player name.
        score: Tournament score.
        rank: Tournament rank.
        clan: Player clan, if any.
    """

    tag: str
    name: str
    score: int
    rank: int
    clan: ClanBase | None = None


class TournamentDetail(Tournament):
    """Detailed tournament returned by ``GET /tournaments/{tournamentTag}``.

    Attributes:
        started_time: Start timestamp of the tournament.
        members_list: Tournament participants.
    """

    started_time: str | None = None
    members_list: list[TournamentPlayer] = Field(default_factory=list)


class BattleLogTeam(SupercellModel):
    """One side of a battle log entry.

    Attributes:
        tag: Player tag.
        name: Player name.
        starting_trophies: Trophies before the battle.
        trophy_change: Trophy delta after the battle.
        crowns: Crowns scored in the battle.
        king_tower_hit_points: Remaining king tower hit points.
        princess_towers_hit_points: Remaining princess tower hit points.
        clan: Player clan, if any.
        cards: Cards used in the battle deck.
    """

    tag: str
    name: str
    starting_trophies: int
    trophy_change: int
    crowns: int
    king_tower_hit_points: int | None = None
    princess_towers_hit_points: list[int] | None = None
    clan: ClanBase | None = None
    cards: list[Card]


class BattleLogEntry(SupercellModel):
    """Single battle log entry.

    Attributes:
        type: Battle type.
        battle_time: Battle timestamp.
        is_ladder_tournament: Whether the battle was a ladder tournament match.
        arena: Arena where the battle took place.
        game_mode: Battle game mode.
        deck_selection: Deck selection mode.
        team: Player's team side.
        opponent: Opponent's team side.
    """

    type: str
    battle_time: str
    is_ladder_tournament: bool
    arena: Arena
    game_mode: GameMode
    deck_selection: str
    team: list[BattleLogTeam]
    opponent: list[BattleLogTeam]


class WarParticipant(SupercellModel):
    """Participant of a clan war or river race.

    Attributes:
        tag: Player tag.
        name: Player name.
        cards_earned: Cards earned during the war.
        battles_played: Battles played.
        collection_day_battles_played: Collection day battles played.
        wins: Battles won.
        number_of_battles: Total battles available.
    """

    tag: str
    name: str
    cards_earned: int
    battles_played: int
    collection_day_battles_played: int
    wins: int
    number_of_battles: int


class RiverRaceClanParticipant(SupercellModel):
    """Participant entry inside a river race clan.

    The reference document does not enumerate the fields of this model, so the
    commonly returned fields are declared as optional.

    Attributes:
        tag: Player tag.
        name: Player name.
        fame: Fame earned by the participant.
        repair_points: Repair points earned.
        boat_attacks: Boat attacks performed.
        decks_used: Decks used in the race.
        decks_used_today: Decks used today.
    """

    tag: str | None = None
    name: str | None = None
    fame: int | None = None
    repair_points: int | None = None
    boat_attacks: int | None = None
    decks_used: int | None = None
    decks_used_today: int | None = None


class RiverRaceClan(SupercellModel):
    """Clan entry inside a river race.

    Attributes:
        tag: Clan tag.
        name: Clan name.
        badge_id: Clan badge identifier.
        clan_score: Current clan score.
        fame: Fame earned by the clan.
        repair_points: Repair points earned by the clan.
        finish_time: Timestamp when the clan finished the race.
        participants: Clan participants in the race.
    """

    tag: str
    name: str
    badge_id: int
    clan_score: int
    fame: int
    repair_points: int
    finish_time: str | None = None
    participants: list[RiverRaceClanParticipant]


class RiverRaceLogEntry(SupercellModel):
    """One historical river race entry returned by the river race log.

    Attributes:
        season_id: River race season identifier.
        created_date: Entry creation timestamp.
        standings: Final clan standings for the race.
    """

    season_id: int | None = None
    created_date: str | None = None
    standings: list[RiverRaceClan] = Field(default_factory=list)


class RiverRace(SupercellModel):
    """River race state returned by ``GET /clans/{clanTag}/currentriverrace``.

    Attributes:
        state: Race state.
        war_end_time: Timestamp when the race ends.
        collection_end_time: Timestamp when the collection phase ends.
        clan: The requested clan's race entry.
        participants: The requested clan's participants.
        clans: All clans taking part in the race.
    """

    state: str
    war_end_time: str
    collection_end_time: str
    clan: RiverRaceClan | None = None
    participants: list[WarParticipant]
    clans: list[RiverRaceClan]


class WarClan(SupercellModel):
    """Clan standing in a classic clan war.

    The reference document lists ``battlesRemaining``/``battlesPlayed``
    together for this model, so both are optional.

    Attributes:
        tag: Clan tag.
        name: Clan name.
        badge_id: Clan badge identifier.
        clan_score: Clan score.
        participants: Number of participating members.
        crowns: Crowns scored in the war.
        battles_remaining: Battles remaining.
        battles_played: Battles played.
        wins: Battles won.
    """

    tag: str
    name: str
    badge_id: int
    clan_score: int
    participants: int | None = None
    crowns: int | None = None
    battles_remaining: int | None = None
    battles_played: int | None = None
    wins: int | None = None


#: Alias kept for the name used in the reference document.
WarStandingClan = WarClan


class WarCurrent(SupercellModel):
    """Current clan war state returned by ``GET /clans/{clanTag}/currentwar``.

    Attributes:
        state: Current war state.
        war_end_time: Timestamp when the war ends.
        clan: The requested clan's war entry.
        participants: The requested clan's participants.
        clans: All clans taking part in the war, when provided.
    """

    state: str
    war_end_time: str | None = None
    clan: WarClan | None = None
    participants: list[WarParticipant] = Field(default_factory=list)
    clans: list[WarClan] = Field(default_factory=list)


class War(SupercellModel):
    """Clan war entry returned by war log endpoints.

    Attributes:
        season_id: War season identifier.
        created_date: War creation timestamp.
        participants: War participants.
        standings: Clan standings.
    """

    season_id: int
    created_date: str
    participants: list[WarParticipant]
    standings: list[WarClan]


class ClanRanked(SupercellModel):
    """Clan entry in a location clan ranking.

    Attributes:
        tag: Clan tag.
        name: Clan name.
        rank: Current rank.
        previous_rank: Previous rank.
        location: Clan location.
        clan_score: Clan score.
        badge_id: Clan badge identifier.
        members: Number of clan members.
    """

    tag: str
    name: str
    rank: int
    previous_rank: int
    location: Location
    clan_score: int
    badge_id: int
    members: int


class ClanWarRanked(ClanRanked):
    """Clan entry in a location clan war ranking.

    Shares the same fields as :class:`ClanRanked`.
    """


class PlayerRanked(SupercellModel):
    """Player entry in a location player ranking.

    Attributes:
        tag: Player tag.
        name: Player name.
        exp_level: Experience level.
        trophies: Trophy count.
        rank: Current rank.
        previous_rank: Previous rank.
        clan: Player clan, if any.
        arena: Current arena.
    """

    tag: str
    name: str
    exp_level: int
    trophies: int
    rank: int
    previous_rank: int
    clan: ClanBase | None = None
    arena: Arena


class Chest(SupercellModel):
    """Upcoming chest entry.

    Attributes:
        index: Position in the chest cycle.
        name: Chest name.
    """

    index: int
    name: str


class ChestList(SupercellModel):
    """Upcoming chests returned by ``GET /players/{playerTag}/upcomingchests``.

    Attributes:
        items: Upcoming chests.
    """

    items: list[Chest]


class ClanMemberList(PagedList[ClanMember]):
    """Paginated list of clan members."""


class ClanSearchResult(PagedList[ClanSearchItem]):
    """Paginated result of a clan search."""


class ClanRankingList(PagedList[ClanRanked]):
    """Paginated list of ranked clans."""


class ClanWarsRankingList(PagedList[ClanWarRanked]):
    """Paginated list of ranked clans by clan war performance."""


class TournamentSearchResult(PagedList[Tournament]):
    """Paginated result of a tournament search."""


class PlayerRankingList(PagedList[PlayerRanked]):
    """Paginated list of ranked players."""


class CardList(PagedList[Card]):
    """Paginated list of all cards."""


class LocationList(PagedList[Location]):
    """Paginated list of all locations."""


class RiverRaceLog(PagedList[RiverRaceLogEntry]):
    """Paginated river race history."""


class WarLog(PagedList[War]):
    """Paginated clan war history."""

"""Pydantic models for the Brawl Stars API.

Shapes follow the community-maintained Brawl Stars schema. That source is
archived and marked work in progress, so a few fields are typed permissively
(see field docstrings).
"""

from pydantic import AliasChoices, Field

from . import PagedList, SupercellModel

__all__ = [
    "Battle",
    "BattleList",
    "BattleLogBrawler",
    "BattleLogTeam",
    "Brawler",
    "BrawlerList",
    "Club",
    "ClubMember",
    "ClubMemberList",
    "Event",
    "Gadget",
    "Gadgets",
    "MemberOfClub",
    "NameColor",
    "Player",
    "PlayerBattleLog",
    "RankingBrawler",
    "RankingBrawlerList",
    "RankingClub",
    "RankingClubList",
    "RankingPlayer",
    "RankingPlayerList",
    "StarPower",
    "StarPowers",
]


class NameColor(SupercellModel):
    """Structured form of ``nameColor`` shown by some schema versions.

    The Brawl Stars schema inconsistently describes ``nameColor`` as a string
    and as an array of these objects, so fields accepting it use the union
    ``str | list[NameColor]``.

    Attributes:
        id: Color identifier.
        icon: Color icon reference.
    """

    id: int | None = None
    icon: str | None = None


class MemberOfClub(SupercellModel):
    """Trimmed club shape embedded in player and ranking models.

    Attributes:
        tag: Club tag.
        name: Club name.
    """

    tag: str
    name: str


class StarPower(SupercellModel):
    """Star power reference.

    Attributes:
        id: Star power identifier.
        name: Star power name.
    """

    id: int
    name: str


#: Alias kept for the plural name used in the reference document.
StarPowers = StarPower


class Gadget(SupercellModel):
    """Gadget reference.

    Attributes:
        id: Gadget identifier.
        name: Gadget name.
    """

    id: int
    name: str


#: Alias kept for the plural name used in the reference document.
Gadgets = Gadget


class Brawler(SupercellModel):
    """Owned brawler entry.

    Attributes:
        id: Brawler identifier.
        name: Brawler name.
        power: Power level.
        rank: Brawler rank.
        trophies: Current trophies.
        highest_trophies: Highest trophies reached.
        star_powers: Unlocked star powers.
        gadgets: Unlocked gadgets.
    """

    id: int
    name: str
    power: int
    rank: int
    trophies: int
    highest_trophies: int
    star_powers: list[StarPower]
    gadgets: list[Gadget]


class BrawlerList(SupercellModel):
    """Global brawler catalog.

    Attributes:
        items: Catalog brawlers.
    """

    items: list[Brawler]


class Player(SupercellModel):
    """Player profile returned by ``GET /players/{playerTag}``.

    Attributes:
        tag: Player tag.
        name: Player name.
        name_color: Player name color.
        trophies: Current trophies.
        highest_trophies: Highest trophies reached.
        highest_power_play_points: Highest Power Play points.
        exp_level: Experience level.
        exp_points: Experience points.
        is_qualified_from_championship_challenge: Championship challenge
            qualification flag.
        three_vs_three_victories: 3v3 victories (API field
            ``3vs3Victories``).
        solo_victories: Solo Showdown victories.
        duo_victories: Duo Showdown victories.
        best_robo_rumble_time: Best Robo Rumble time.
        best_time_as_big_brawler: Best Big Brawler time.
        club: Current club, or ``None`` if the player is clubless.
        brawlers: Owned brawlers.
    """

    tag: str
    name: str
    name_color: str | list[NameColor] | None = None
    trophies: int
    highest_trophies: int
    highest_power_play_points: int
    exp_level: int
    exp_points: int
    is_qualified_from_championship_challenge: bool
    three_vs_three_victories: int = Field(alias="3vs3Victories")
    solo_victories: int
    duo_victories: int
    best_robo_rumble_time: int
    best_time_as_big_brawler: int
    club: MemberOfClub | None = None
    brawlers: list[Brawler]


class ClubMember(SupercellModel):
    """Club member entry.

    Attributes:
        tag: Player tag.
        name: Player name.
        trophies: Trophy count.
        role: Role within the club.
        name_color: Player name color.
    """

    tag: str
    name: str
    trophies: int
    role: str
    name_color: str | list[NameColor] | None = None


class Club(SupercellModel):
    """Club details returned by ``GET /clubs/{clubTag}``.

    Attributes:
        tag: Club tag.
        name: Club name.
        description: Club description.
        type: Club type.
        trophies: Club trophies.
        required_trophies: Trophies required to join.
        members: Club members.
    """

    tag: str
    name: str
    description: str
    type: str
    trophies: int
    required_trophies: int
    members: list[ClubMember]


class ClubMemberList(PagedList[ClubMember]):
    """Paginated list of club members."""


class Event(SupercellModel):
    """Battle event reference.

    Attributes:
        id: Event identifier.
        mode: Game mode name.
        map: Map name.
    """

    id: int
    mode: str
    map: str


class BattleLogBrawler(SupercellModel):
    """Brawler used in a battle log entry.

    Attributes:
        id: Brawler identifier.
        name: Brawler name.
        power: Power level.
        trophies: Brawler trophies.
    """

    id: int
    name: str
    power: int
    trophies: int


class BattleLogTeam(SupercellModel):
    """Participant side of a battle log entry.

    The archived Brawl Stars schema describes ``brawler`` as a list, while
    live responses normally contain a single object. Both forms are accepted.

    Attributes:
        tag: Player tag.
        name: Player name.
        brawler: Brawler(s) used by the participant.
    """

    tag: str
    name: str
    brawler: BattleLogBrawler | list[BattleLogBrawler]


class Battle(SupercellModel):
    """Battle details inside a battle log entry.

    Attributes:
        mode: Game mode name.
        type: Battle type.
        rank: Resulting rank.
        trophy_change: Trophy delta.
        players: Battle participants.
    """

    mode: str
    type: str
    rank: int
    trophy_change: int
    players: list[BattleLogTeam]


class BattleList(SupercellModel):
    """Single battle log entry.

    The archived schema wraps ``event`` and ``battle`` in lists, whereas live
    responses return single objects; both forms are accepted.

    Attributes:
        battle_time: Battle timestamp.
        event: Event information.
        battle: Battle results.
    """

    battle_time: str
    event: Event | list[Event]
    battle: Battle | list[Battle]


class PlayerBattleLog(PagedList[BattleList]):
    """Paginated player battle log.

    Returned by ``GET /players/{playerTag}/battlelog``.
    """


class RankingPlayer(SupercellModel):
    """Player entry in a country ranking.

    Attributes:
        tag: Player tag.
        name: Player name.
        name_color: Player name color.
        trophies: Trophy count.
        rank: Ranking position.
        club: Player club, if any.
    """

    tag: str
    name: str
    name_color: str | list[NameColor] | None = None
    trophies: int
    rank: int
    club: MemberOfClub | None = None


class RankingClub(SupercellModel):
    """Club entry in a country ranking.

    Attributes:
        tag: Club tag.
        name: Club name.
        trophies: Club trophies.
        rank: Ranking position.
        member_count: Number of club members (API field ``membercount``).
    """

    tag: str
    name: str
    trophies: int
    rank: int
    member_count: int = Field(
        validation_alias=AliasChoices("memberCount", "membercount")
    )


class RankingBrawler(SupercellModel):
    """Brawler entry in a country brawler ranking.

    Attributes:
        tag: Player tag.
        name: Player name.
        name_color: Player name color.
        trophies: Brawler trophy count.
        club: Player club, if any.
    """

    tag: str
    name: str
    name_color: str | list[NameColor] | None = None
    trophies: int
    club: MemberOfClub | None = None


class RankingPlayerList(PagedList[RankingPlayer]):
    """Paginated list of ranked players for a country.

    The reference document describes the item fields directly on the list
    model; the SDK exposes them as ``items`` to match every other list
    endpoint's ``{"items": [...], "paging": ...}`` envelope.
    """


class RankingClubList(PagedList[RankingClub]):
    """Paginated list of ranked clubs for a country."""


class RankingBrawlerList(PagedList[RankingBrawler]):
    """Paginated list of ranked brawlers for a country."""

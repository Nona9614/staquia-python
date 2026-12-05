"""Python-only behavior of the errors: hierarchy, messages, pattern matching and pickling."""

import pickle

import pytest

from staquia import (
    CollisionRiskError,
    CreateError,
    Direction,
    Err,
    InvalidCharacterError,
    LexicalError,
    LexicalErrorKind,
    Noise,
    PositionError,
    StaquiaError,
    SystemMismatchError,
    SystemOverflowError,
    ThresholdReachedError,
)


def test_every_error_is_a_staquia_error() -> None:
    errors: list[StaquiaError] = [
        CreateError.length(0, 15),
        SystemOverflowError("zzzzz!", length=6, limit=20, direction=Direction.NEXT),
        SystemMismatchError("#####!"),
        InvalidCharacterError("abC", 2),
        ThresholdReachedError("m" * 17, length=17, threshold=17),
        CollisionRiskError("mmmmnq", random=1),
        LexicalError.not_found(9),
    ]
    assert all(isinstance(error, StaquiaError) for error in errors)
    assert all(isinstance(error, PositionError) for error in errors[1:6])


def test_create_error_is_a_value_error() -> None:
    with pytest.raises(ValueError, match=r"got 1\.5"):
        raise CreateError.threshold(1.5)


@pytest.mark.parametrize(
    ("error", "message"),
    [
        (CreateError.order("a", "!", "z"), "The characters must be zero < first <= last (got 'a', '!', 'z')."),
        (CreateError.character("😀"), "The character U+1F600 can't be used"),
        (CreateError.few_characters(1), "(got 1 characters)"),
        (CreateError.unsorted(3), "(the character at index 3 is not greater than the one before it)"),
        (CreateError.noise(3, Noise.HIGH), "The noise 'high' takes 2 digits of lz, which must leave at least 2"),
    ],
)
def test_create_errors_explain_the_configuration(error: CreateError, message: str) -> None:
    assert message in str(error)


def test_an_overflow_marks_a_cut_position() -> None:
    error = SystemOverflowError("aaaaaaaaaaaaaaaaaaaaa", length=30, limit=20)
    assert str(error) == (
        "The position \"aaaaaaaaaaaaaaaaaaaaa...\" caused an overflow as its length '30' is bigger than the allowed "
        "system length '20'."
    )
    assert error.direction is None


def test_an_edge_tells_its_direction() -> None:
    error = SystemOverflowError("!!!!!m", length=6, limit=20, direction=Direction.PREVIOUS)
    assert "has no previous value" in str(error)
    assert "already the first value" in str(error)


def test_invalid_character_has_no_position() -> None:
    error = InvalidCharacterError("ab?", 2, digits='one of the characters "!abc"')
    assert error.position is None
    assert error.character == "?"
    assert str(error).endswith('(one of the characters "!abc").')


def test_warnings_keep_a_usable_position() -> None:
    def usable(result: Err[PositionError]) -> object:
        match result:
            case Err(ThresholdReachedError(position) | CollisionRiskError(position)):
                return position
            case _:
                return None

    assert usable(Err(ThresholdReachedError("mmmmmmmmmmmmmmmmm", length=17, threshold=17))) == "mmmmmmmmmmmmmmmmm"
    assert usable(Err(CollisionRiskError("mmmmnq", random=1))) == "mmmmnq"
    assert usable(Err(SystemMismatchError("#####!"))) is None


def test_lexical_errors_compare_their_kind_with_strings() -> None:
    error = LexicalError.duplicate_id(1)
    assert error.kind == "duplicate-id"
    assert error.kind is LexicalErrorKind.DUPLICATE_ID
    assert error.id == 1


@pytest.mark.parametrize(
    ("error", "message"),
    [
        (LexicalError.not_adjacent(3, 1, 2), "The item before (id: 1) and the item after (id: 2) are not adjacent."),
        (LexicalError.not_adjacent(3, 1, None), "The item before (id: 1) is not the last item"),
        (LexicalError.not_adjacent(3, None, 2), "The item after (id: 2) is not the first item"),
        (LexicalError.self_neighbor(3), "can't be moved next to itself"),
    ],
)
def test_move_errors_are_not_adjacent(error: LexicalError, message: str) -> None:
    assert error.kind is LexicalErrorKind.NOT_ADJACENT
    assert error.id == 3
    assert message in str(error)


def test_no_neighbor_is_a_position_error() -> None:
    error = LexicalError.missing_neighbors(3)
    assert error.kind is LexicalErrorKind.POSITION
    assert "At least the item before or after must be provided" in str(error)


def test_a_position_error_is_the_cause_of_a_lexical_error() -> None:
    reason = ThresholdReachedError("m" * 17, length=17, threshold=17)
    error = LexicalError.from_position(reason, 7)
    assert error.kind is LexicalErrorKind.POSITION
    assert error.__cause__ is reason
    assert str(error) == str(reason)

    invalid = LexicalError.invalid_position(7, "", None)
    assert invalid.__cause__ is None
    assert "The position is empty. Use untrusted=True to repair it." in str(invalid)


def test_not_ordered_tells_both_items() -> None:
    error = LexicalError.not_ordered(2, 1, "mmmmn!", 5, "mmmmm!")
    assert error.kind is LexicalErrorKind.NOT_ORDERED
    assert "(index 2: id 5 'mmmmm!' is not after id 1 'mmmmn!')" in str(error)
    assert 'COLLATE "C"' in str(error)


@pytest.mark.parametrize(
    "error",
    [
        CreateError.length(0, 15),
        SystemOverflowError("zzzzz!", length=6, limit=20, direction=Direction.NEXT),
        InvalidCharacterError("abC", 2),
        ThresholdReachedError("m" * 17, length=17, threshold=17),
        LexicalError.not_found("a"),
    ],
)
def test_errors_survive_pickling(error: StaquiaError) -> None:
    copy = pickle.loads(pickle.dumps(error))
    assert type(copy) is type(error)
    assert str(copy) == str(error)
    assert vars(copy) == vars(error)

from tools.mob_tripo.cuboid_cohesion import connected_components
import pytest

DOC = {'meta': {'model_format': 'free'}}


def cube(lower, upper, angle=0, origin=(0, 0, 0)):
    return {'from': lower, 'to': upper, 'rotation': [0, 0, angle], 'origin': list(origin)}


def test_contact_chain_and_floating_piece_are_separate_components():
    cubes = [cube([0, 0, 0], [1, 1, 1]), cube([1, 0, 0], [2, 1, 1]),
             cube([1.9, 0, 0], [3, 1, 1]), cube([4, 0, 0], [5, 1, 1])]
    assert connected_components(cubes, DOC) == [[0, 1, 2], [3]]


def test_overlapping_axis_aligned_bounds_do_not_join_separated_diagonal_rods():
    cubes = [cube([-2, -.1, -.1], [2, .1, .1], 45),
             cube([-2, .5, -.1], [2, .7, .1], 45)]
    assert connected_components(cubes, DOC) == [[0], [1]]


def test_perpendicular_rotated_rods_intersect():
    assert connected_components([cube([-2, -.1, -.1], [2, .1, .1], 45),
                                 cube([-2, -.1, -.1], [2, .1, .1], -45)], DOC) == [[0, 1]]


def test_small_real_gap_is_not_hidden_by_contact_tolerance():
    assert connected_components([cube([0, 0, 0], [1, 1, 1]),
                                 cube([1.00001, 0, 0], [2, 1, 1])], DOC) == [[0], [1]]


@pytest.mark.parametrize('upper', [[0, 1, 1], [-1, 1, 1]])
def test_rejects_degenerate_or_inverted_boxes(upper):
    with pytest.raises(ValueError, match='positive-volume'):
        connected_components([cube([0, 0, 0], upper)], DOC)

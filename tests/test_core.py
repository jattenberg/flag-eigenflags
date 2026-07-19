"""Tests for flag eigenflags core utilities."""

import math

import numpy as np
import pytest

from flag_eigenflags.cli import resolve_win_weight_scheme
from flag_eigenflags.core import _fit_pca, component_to_image, load_flag_vector
from flag_eigenflags.teams import world_cup_win_weight


class TestResolveWinWeightScheme:
    """Tests for CLI win-weight scheme resolution."""

    def test_unweighted_by_default(self) -> None:
        """No flags should leave PCA unweighted."""
        assert resolve_win_weight_scheme(False, None) is None

    def test_weight_by_wins_defaults_to_log(self) -> None:
        """Legacy --weight-by-wins flag should map to log scheme."""
        assert resolve_win_weight_scheme(True, None) == "log"

    def test_explicit_scheme_overrides_boolean(self) -> None:
        """--win-weight-scheme should win when both flags are set."""
        assert resolve_win_weight_scheme(True, "sqrt") == "sqrt"


class TestWorldCupWinWeight:
    """Tests for World Cup win weight helper."""

    def test_log_winners_rank_above_never_winners(self) -> None:
        """Multi-time champions should receive higher log weights."""
        assert world_cup_win_weight("Brazil", scheme="log") > world_cup_win_weight(
            "Spain", scheme="log"
        )
        assert world_cup_win_weight("Spain", scheme="log") > world_cup_win_weight(
            "Japan", scheme="log"
        )

    def test_log_never_winner_uses_floor(self) -> None:
        """Never-winners should still have positive weight via the floor."""
        assert world_cup_win_weight("Japan", scheme="log") == 1.0

    @pytest.mark.parametrize(
        ("scheme", "brazil", "japan"),
        [
            ("sqrt", 1.0 + math.sqrt(6) - 1.0, 1.0),
            ("linear", 6.0, 1.0),
            ("one_plus", 6.0, 1.0),
            ("wins", 5.0, 1.0),
        ],
    )
    def test_scheme_formulas(self, scheme: str, brazil: float, japan: float) -> None:
        """Each scheme should apply its documented formula."""
        assert world_cup_win_weight("Brazil", scheme=scheme) == pytest.approx(brazil)
        assert world_cup_win_weight("Japan", scheme=scheme) == pytest.approx(japan)

    def test_one_plus_ignores_floor(self) -> None:
        """one_plus scheme should not add a configurable floor."""
        assert world_cup_win_weight("Japan", scheme="one_plus", floor=99.0) == 1.0


class TestFitPca:
    """Tests for unweighted and weighted PCA fitting."""

    def test_unweighted_mean_matches_arithmetic_average(self) -> None:
        """Unweighted PCA mean should equal the simple row average."""
        X = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]], dtype=np.float64)
        _pca, x_mean, _centered, scores = _fit_pca(X, n_components=1)
        assert np.allclose(x_mean, X.mean(axis=0))
        assert scores.shape == (3, 1)

    def test_weighted_mean_matches_numpy_average(self) -> None:
        """Weighted PCA mean should match np.average with normalized weights."""
        X = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]], dtype=np.float64)
        weights = np.array([1.0, 1.0, 3.0], dtype=np.float64)
        _pca, x_mean, _centered, scores = _fit_pca(
            X,
            n_components=1,
            sample_weights=weights,
        )
        w_norm = weights * (len(weights) / weights.sum())
        assert np.allclose(x_mean, np.average(X, axis=0, weights=w_norm))
        assert scores.shape == (3, 1)

    def test_weighted_pca_scores_shape(self) -> None:
        """Weighted fit should return scores with shape (n_samples, n_components)."""
        rng = np.random.default_rng(0)
        X = rng.random((8, 12), dtype=np.float64)
        weights = np.array([1.0, 1.0, 2.0, 1.0, 3.0, 1.0, 1.0, 2.5], dtype=np.float64)
        _pca, _mean, _centered, scores = _fit_pca(
            X,
            n_components=3,
            sample_weights=weights,
        )
        assert scores.shape == (8, 3)


class TestComponentToImage:
    """Tests for PCA component visualization mapping."""

    def test_zero_component_is_mid_gray(self) -> None:
        """A zero component should map to neutral 0.5 gray."""
        component = np.zeros(64 * 96 * 3, dtype=np.float32)
        image = component_to_image(component, flag_size=(64, 96))
        assert image.shape == (64, 96, 3)
        assert np.allclose(image, 0.5)

    def test_output_is_clipped_to_unit_interval(self) -> None:
        """Extreme component values should still produce valid RGB."""
        component = np.linspace(-3.0, 3.0, 64 * 96 * 3, dtype=np.float32)
        image = component_to_image(component, flag_size=(64, 96))
        assert image.min() >= 0.0
        assert image.max() <= 1.0


class TestLoadFlagVector:
    """Tests for flag image vectorization."""

    def test_vector_length_matches_flag_size(self, tmp_path) -> None:
        """Flattened vector length should be height * width * 3."""
        from PIL import Image

        path = tmp_path / "test.png"
        Image.new("RGB", (96, 64), color=(255, 0, 0)).save(path)

        vector = load_flag_vector(path, flag_size=(64, 96))
        assert vector.shape == (64 * 96 * 3,)
        assert vector.max() <= 1.0
        assert vector.min() >= 0.0

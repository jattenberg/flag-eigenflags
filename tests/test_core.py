"""Tests for flag eigenflags core utilities."""

import numpy as np

from flag_eigenflags.core import _fit_pca, component_to_image, load_flag_vector
from flag_eigenflags.teams import world_cup_win_weight


class TestWorldCupWinWeight:
    """Tests for World Cup win weight helper."""

    def test_winners_rank_above_never_winners(self) -> None:
        """Multi-time champions should receive higher weights than zero-win nations."""
        assert world_cup_win_weight("Brazil") > world_cup_win_weight("Spain")
        assert world_cup_win_weight("Spain") > world_cup_win_weight("Japan")

    def test_never_winner_uses_floor(self) -> None:
        """Never-winners should still have positive weight via the floor."""
        assert world_cup_win_weight("Japan") == 1.0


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

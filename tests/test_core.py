"""Tests for flag eigenflags core utilities."""

import numpy as np

from flag_eigenflags.core import component_to_image, load_flag_vector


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

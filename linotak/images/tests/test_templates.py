from django.test import TestCase

from ..models import (
    Image,
)
from ..size_spec import SizeSpec
from ..templatetags.image_representations import (
    _image_longdesc_attr,
    _image_representation,
)
from .mixins import ImageTestMixin


class TestImageRepresentationFilter(TestCase):

    def test_given_svg_generates_svg(self):
        image = Image.objects.create(
            data_url="http://example.com/foo.svg", media_type="image/svg+xml"
        )
        size_spec = SizeSpec(1000, 500)

        result = _image_representation(image, size_spec)

        self.assertEqual(
            result,
            '<svg width="1000px" height="500px" viewBox="0 0 1000 500">'
            '<image width="1000" height="500" xlink:href="http://example.com/foo.svg"/>'
            "</svg>",
        )

    def test_shrinks_to_fit_svg_if_size_known(self):
        image = Image.objects.create(
            data_url="http://example.com/foo.svg",
            media_type="image/svg+xml",
            width=600,
            height=400,
        )
        size_spec = SizeSpec(300, 300)

        result = _image_representation(image, size_spec)

        self.assertEqual(
            result,
            '<svg width="300px" height="200px" viewBox="0 0 300 200">'
            '<image width="300" height="200" xlink:href="http://example.com/foo.svg"/>'
            "</svg>",
        )

    def test_scales_up_svg(self):
        image = Image.objects.create(
            data_url="http://example.com/foo.svg",
            media_type="image/svg+xml",
            width=600,
            height=400,
        )
        size_spec = SizeSpec(900, 900)

        result = _image_representation(image, size_spec)

        self.assertEqual(
            result,
            '<svg width="900px" height="600px" viewBox="0 0 900 600">'
            '<image width="900" height="600" xlink:href="http://example.com/foo.svg"/>'
            "</svg>",
        )

    def test_slices_if_cropped(self):
        image = Image.objects.create(
            data_url="http://example.com/foo.svg",
            media_type="image/svg+xml",
            width=600,
            height=400,
        )
        size_spec = SizeSpec.of_square(600)

        result = _image_representation(image, size_spec)

        self.assertEqual(
            result,
            '<svg width="600px" height="600px" viewBox="0 0 900 600" preserveAspectRatio="xMidYMid slice">'
            '<image width="900" height="600" xlink:href="http://example.com/foo.svg"/>'
            "</svg>",
        )


class TestImageRepresentationTag(ImageTestMixin, TestCase):

    def test_resolves_urls_when_given_base_url(self):
        # Should really get a better test iamge …
        self.given_image_with_data("1200x600.png")
        self.with_representation("1200x600.png", width=1200, height=600)
        self.with_representation("800x400.png", width=800, height=400)

        with self.settings(MEDIA_URL="/media/"):
            result = _image_representation(
                self.image,
                SizeSpec.parse("800x400"),
                base_url="http://frodo.notes.example/",
            )

        self.assertIn(
            f'src="http://frodo.notes.example/media{self.representation.content.url}"',
            result,
        )
        self.assertIn(
            f'srcset="http://frodo.notes.example/media{self.representation.content.url} 800w',
            result,
        )


class TestImageLongdescAttr(ImageTestMixin, TestCase):
    def test_no_description_means_no_longdesc_attr(self):
        self.given_image_with_data("37x57.jpeg")

        self.assertFalse(_image_longdesc_attr(self.image))

    def test_converts_description_to_url(self):
        self.given_image_with_data("37x57.jpeg", description="Text of description.")

        self.assertRegex(
            _image_longdesc_attr(self.image),
            r"^data:text/html;charset=UTF-8,.*Text%20of%20description\..*",
        )

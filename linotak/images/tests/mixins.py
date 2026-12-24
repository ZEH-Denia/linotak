from pathlib import Path
import tempfile

import responses
from django.core.files.base import ContentFile
from django.core.files.storage import FileSystemStorage

from ..models import Image, Representation


class ImageTestMixin:

    # How we obtain real test files:
    data_dir = Path(__file__).parent / "test-data"
    data_storage = FileSystemStorage(location=data_dir)

    image: Image | None = None
    representation: Representation | None = None
    data: bytes | None = None

    def setUp(self):
        self.media_dir = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(self.settings(MEDIA_ROOT=self.media_dir, MEDIA_URL="/media"))

    def tearDown(self):
        if self.image and self.image.cached_data:
            for rep in self.image.representations.all():
                rep.content.delete()
            self.image.cached_data.delete()

    def given_image_with_data(self, file_name, sniffed=True, **kwargs):
        self.data = (self.data_dir / file_name).read_bytes()
        self.image = Image.objects.create(data_url="http://example.com/69", **kwargs)
        self.image.cached_data.save(file_name, ContentFile(self.data))
        if sniffed:
            self.image.sniff(save=True)

    def with_representation(self, file_name, **kwargs):
        self.data = (self.data_dir / file_name).read_bytes()
        kwargs.setdefault("is_cropped", False)
        self.representation = Representation.objects.create(image=self.image, **kwargs)
        self.representation.content.save(file_name, ContentFile(self.data))

    def given_downloadable_image(
        self, data=None, file_name=None, media_type="image/png", **kwargs
    ):
        if not file_name:
            file_name = "234x123.png"
        self.data = (
            data if data is not None else (self.data_dir / file_name).read_bytes()
        )
        img_src = "http://example.com/" + file_name
        self.image = Image.objects.create(data_url=img_src, **kwargs)
        responses.get(img_src, body=self.data, content_type=media_type)

    def then_retrieved_and_sniffed(self, media_type="image/png", width=234, height=123):
        self.assertEqual(self.image.media_type.split(";", 1)[0], media_type)
        self.assertEqual(self.image.width, width)
        self.assertEqual(self.image.height, height)
        with self.image.cached_data.open() as f:
            actual = f.read()
        self.assertEqual(actual, self.data)
        self.assertTrue(self.image.retrieved)

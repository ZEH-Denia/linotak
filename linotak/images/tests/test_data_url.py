from django.test import TestCase

from ...utils import create_data_url


class TestDataURL(TestCase):
    def test_url_encodes_text_by_default(self):
        result = create_data_url("text/html;charset=UTF-8", "Hello, world!")

        self.assertEqual(result, "data:text/html;charset=UTF-8,Hello%2C%20world%21")

    def test_base64_encodes_bytes_by_default(self):
        result = create_data_url("text/html;charset=UTF-8", b"Hello, World!")

        self.assertEqual(
            result, "data:text/html;charset=UTF-8;base64,SGVsbG8sIFdvcmxkIQ=="
        )

    def test_can_base64_encode_text(self):
        result = create_data_url(
            "text/plain;charset=UTF-8", "ハローワールド！", base64=True
        )

        self.assertEqual(
            result,
            "data:text/plain;charset=UTF-8;base64,44OP44Ot44O844Ov44O844Or44OJ77yB",
        )

    def test_can_url_encode_bytes_i_guess(self):
        # When we supply a bytes value but specify it not be base64-encoded …
        result = create_data_url(
            "text/plain;charset=UTF-8", "ハローワールド！".encode("UTF-8"), base64=False
        )

        # Then the result is the same as encoding the decoded text.
        expected = create_data_url("text/plain;charset=UTF-8", "ハローワールド！")
        self.assertEqual(result, expected)

    def test_can_reformat_content_type_attributes(self):
        # When the content type contains spaces or quotes …
        result = create_data_url('text/html; charset="UTF-8"', "foo")

        self.assertEqual(result, "data:text/html;charset=UTF-8,foo")

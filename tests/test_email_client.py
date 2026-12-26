import unittest
from unittest.mock import patch

from infrastructure.external.email.client import ResendEmailClient, _render_report_html


class RenderReportHTMLTests(unittest.TestCase):
    def test_renders_html_document_body_without_markdown_preamble(self):
        rendered = _render_report_html(
            "📌 Relatório da Inspeção\n"
            "<!doctype html><html><head><style>.report { color: red; }</style>"
            "</head><body><main class=\"ai-document\"><h1>Inspeção</h1>"
            "<p>Resultado</p></main></body></html>"
        )

        self.assertIn('<main class="ai-document">', rendered)
        self.assertIn("<h1>Inspeção</h1>", rendered)
        self.assertIn("<p>Resultado</p>", rendered)
        self.assertNotIn("📌 Relatório da Inspeção", rendered)
        self.assertNotIn("<style>", rendered)

    def test_removes_active_html_and_unsafe_attributes(self):
        rendered = _render_report_html(
            '<p onclick="alert(1)">Seguro</p><script>alert(1)</script>'
            '<a href="javascript:alert(1)">link</a>'
        )

        self.assertIn("<p>Seguro</p>", rendered)
        self.assertIn("<a>link</a>", rendered)
        self.assertNotIn("onclick", rendered)
        self.assertNotIn("script", rendered)
        self.assertNotIn("javascript:", rendered)

    def test_escapes_plain_text_and_preserves_line_breaks(self):
        self.assertEqual(
            _render_report_html("Primeira linha\n<texto>"),
            "<p>Primeira linha<br>&lt;texto&gt;</p>",
        )

    def test_formats_markdown_titles_and_paragraphs(self):
        rendered = _render_report_html(
            "**Relatório de Inspeção**\n\n"
            "**Estabelecimento Inspecionado:**\n"
            "Nome: Pipoquinha da Soraya\n"
            "CNPJ: 3432434\n\n"
            "O presente relatório apresenta os resultados da inspeção.\n\n"
            "**1. Documentação Obrigatória**\n"
            "Durante a inspeção, constatou-se conformidade."
        )

        self.assertIn("<h1>Relatório de Inspeção</h1>", rendered)
        self.assertIn("<h2>Estabelecimento Inspecionado:</h2>", rendered)
        self.assertIn(
            "Nome: Pipoquinha da Soraya<br>CNPJ: 3432434", rendered
        )
        self.assertIn(
            "<p>O presente relatório apresenta os resultados da inspeção.</p>",
            rendered,
        )
        self.assertIn("<h2>1. Documentação Obrigatória</h2>", rendered)
        self.assertNotIn("**", rendered)

    @patch("infrastructure.external.email.client.requests.post")
    def test_sends_renderable_html_in_resend_payload(self, post):
        post.return_value.raise_for_status.return_value = None
        client = ResendEmailClient()
        client.api_key = "test-key"
        client.remetente = "noreply@example.com"

        self.assertTrue(
            client.enviar_email(
                "cliente@example.com",
                "Cliente",
                "Estabelecimento",
                "<!doctype html><html><body><h1>Relatório</h1></body></html>",
            )
        )

        email_html = post.call_args.kwargs["json"]["html"]
        self.assertIn("<h1>Relatório</h1>", email_html)
        self.assertNotIn("&lt;h1&gt;", email_html)
        self.assertIn(".inspection-report { color:", email_html)


if __name__ == "__main__":
    unittest.main()

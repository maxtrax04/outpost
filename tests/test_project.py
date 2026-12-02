import ast
import re
import sys
import unittest

import helpers
from helpers import ROOT


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class ReleaseConsistencyTests(unittest.TestCase):
    def test_version_file_is_semver(self):
        self.assertRegex(read("VERSION").strip(), r"^\d+\.\d+\.\d+(-[0-9A-Za-z.]+)?$")

    def test_dockerfile_base_image_is_pinned(self):
        match = re.search(r"^FROM (\S+)", read("Dockerfile"), re.M)
        self.assertIsNotNone(match, "Dockerfile has no FROM line")
        image = match.group(1)
        self.assertRegex(image, r":\d+\.\d+(\.\d+)?(-[a-z0-9.]+)?$", f"{image} should be pinned to a version, not a floating tag")

    def test_changelog_has_an_entry_for_the_current_version(self):
        version = read("VERSION").strip()
        pattern = re.compile(rf"^## \[{re.escape(version)}\]", re.M)
        self.assertRegex(read("CHANGELOG.md"), pattern, "CHANGELOG.md has no entry for this version")

    def test_readme_pictures_exist_and_every_theme_has_one(self):
        # #37: the README shows every built-in theme, and every picture it names is in the repository
        text = read("README.md")
        pictures = set(re.findall(r'(?:src="|\]\()(docs/images/[^")]+)', text))
        for path in sorted(pictures):
            with self.subTest(picture=path):
                self.assertTrue((ROOT / path).is_file())
        themes = sorted(path.name for path in (ROOT / "web" / "themes").iterdir() if path.is_dir())
        self.assertGreaterEqual(len(themes), 7)
        for theme in themes:
            with self.subTest(theme=theme):
                self.assertIn(f"docs/images/themes/{theme}.png", pictures)
        shot = read("tests/browser/take-screenshots.js")
        self.assertEqual(sorted(re.findall(r'"([a-z-]+)"', re.search(r"BUILT_IN = \[([^\]]+)\]", shot).group(1))), themes)

    def test_changelog_has_an_unreleased_section(self):
        self.assertIn("## [Unreleased]", read("CHANGELOG.md"))


class DependencyTests(unittest.TestCase):
    """Outpost uses only Python's standard library; keep it that way, or make the Dockerfile install packages."""

    def imported_modules(self):
        local = {path.stem for path in (ROOT / "app").rglob("*.py")} | {"providers"}
        found = set()
        for path in (ROOT / "app").rglob("*.py"):
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if isinstance(node, ast.Import):
                    found.update(alias.name.split(".")[0] for alias in node.names)
                elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    found.add(node.module.split(".")[0])
        return found - local

    def test_app_imports_only_the_standard_library(self):
        third_party = sorted(name for name in self.imported_modules() if name not in sys.stdlib_module_names)
        self.assertEqual(third_party, [], "Third-party imports need a requirements.txt and a pip install step in the Dockerfile")

    def test_dockerfile_matches_requirements(self):
        requirements = ROOT / "requirements.txt"
        has_packages = requirements.exists() and any(
            line.strip() and not line.strip().startswith("#") for line in requirements.read_text(encoding="utf-8").splitlines()
        )
        installs = "requirements.txt" in read("Dockerfile")
        self.assertEqual(installs, has_packages,
                         "The Dockerfile should install requirements.txt if (and only if) it lists packages")


class AutomationTests(unittest.TestCase):
    def test_workflows_exist(self):
        for name in ("ci.yml", "release.yml"):
            with self.subTest(workflow=name):
                self.assertTrue((ROOT / ".github" / "workflows" / name).exists())

    def test_dependabot_watches_docker_and_actions(self):
        text = read(".github/dependabot.yml")
        self.assertIn('package-ecosystem: "docker"', text)
        self.assertIn('package-ecosystem: "github-actions"', text)

    def test_release_workflow_marks_only_suffixed_versions_as_prereleases(self):
        text = read(".github/workflows/release.yml")
        self.assertIn('[[ "$version" == *-* ]]', text)
        self.assertNotIn('== 0.*', text)

    def test_release_workflow_publishes_on_version_tags(self):
        text = read(".github/workflows/release.yml")
        self.assertIn('tags: ["v*"]', text)
        self.assertIn("linux/amd64,linux/arm64", text)

    def test_a_stable_release_turns_the_pre_releases_it_replaces_into_drafts(self):
        # Which ones: tests/test_versions.py DraftTests
        text = read(".github/workflows/release.yml")
        step = text[text.index("Turn this version's betas and release candidates into drafts"):]
        self.assertIn("if: ${{ !contains(github.ref_name, '-') }}", step)
        self.assertIn("scripts/draft_prereleases.sh", step)
        self.assertIn("gh release edit \"$tag\" --draft", read("scripts/draft_prereleases.sh"))
        self.assertNotIn("gh release delete", text + read("scripts/draft_prereleases.sh"))


class SettingsDocumentationTests(unittest.TestCase):
    """Every OUTPOST_* setting the code or compose file uses must be documented."""

    def setUp(self):
        sources = list((ROOT / "app").rglob("*.py")) + [ROOT / "docker-compose.yml"]
        names = set()
        for path in sources:
            names.update(re.findall(r"OUTPOST_[A-Z][A-Z0-9_]*", path.read_text(encoding="utf-8")))
        self.names = {name.rstrip("_") for name in names}

    def test_settings_were_found(self):
        self.assertIn("OUTPOST_PROVIDER", self.names)

    def test_settings_are_in_env_example(self):
        text = read(".env.example")
        for name in sorted(self.names):
            with self.subTest(setting=name):
                self.assertIn(name, text)

    def test_settings_are_in_the_settings_guide(self):
        text = read("docs/settings.md")
        for name in sorted(self.names):
            with self.subTest(setting=name):
                self.assertIn(name, text)


class WebServerTests(unittest.TestCase):
    def setUp(self):
        self.conf = read("nginx/default.conf")
        self.theme_pattern = re.compile(re.search(r'location ~ "([^"]+)"', self.conf).group(1))

    def test_dockerfile_installs_the_config(self):
        self.assertIn("COPY nginx/default.conf /etc/nginx/conf.d/default.conf", read("Dockerfile"))

    def test_the_image_carries_the_license_notices(self):
        # MIT asks for its notice in every copy, and the OFL font's license sits next to the font
        self.assertIn("COPY LICENSE THIRD_PARTY.md /usr/share/doc/outpost/", read("Dockerfile"))
        ignored = {line.strip() for line in read(".dockerignore").splitlines()}
        self.assertFalse(ignored & {"LICENSE", "THIRD_PARTY.md", "assets/", "assets/fonts/"})
        self.assertTrue((ROOT / "assets" / "fonts" / "ShareTechMono-OFL.txt").exists())

    def test_weather_data_is_never_cached(self):
        self.assertRegex(self.conf, r'location /data/ \{\s*add_header Cache-Control "no-store";')

    def test_page_files_are_checked_for_changes_on_every_load(self):
        # Set for the whole server (before the first location), so a browser never pairs a new
        # page with old cached scripts after an upgrade
        server_level = re.split(r"^\s*location\b", self.conf, maxsplit=1, flags=re.MULTILINE)[0]
        self.assertIn('add_header Cache-Control "no-cache";', server_level)

    def test_custom_themes_are_checked_before_community_then_built_in_ones(self):
        self.assertRegex(self.conf, r"root /config;\s*try_files \$uri @community_theme;")
        self.assertRegex(self.conf, r"location @community_theme \{\s*root /data/community;\s*try_files \$uri @builtin_theme;")
        self.assertRegex(self.conf, r"location @builtin_theme \{\s*root /usr/share/nginx/html;")

    def test_downloaded_community_themes_are_not_served_from_the_data_folder(self):
        # They are in /data/community, which /data/ would otherwise serve without the theme file rules
        self.assertRegex(self.conf, r"location /data/community/ \{\s*return 404;\s*\}")

    def test_community_theme_paths_are_served(self):
        for good in ("/themes/maxtrax04/weather-desk/theme.css", "/themes/maxtrax04/weather-desk/wordmark-white.svg"):
            with self.subTest(path=good):
                self.assertRegex(good, self.theme_pattern)

    def test_the_community_download_keeps_the_file_types_nginx_serves(self):
        import outpost_community
        served = re.search(r"\\\.\(\?:([a-z0-9|?]+)\)\$", self.theme_pattern.pattern).group(1)
        served = set(served.replace("jpe?g", "jpg|jpeg").split("|"))
        self.assertEqual(outpost_community.FILE_TYPES, served)

    def test_community_themes_are_downloaded_before_the_first_update(self):
        script = read("app/start.sh")
        self.assertLess(script.index("outpost_community.py"), script.index("outpost_updater.py"))
        self.assertIn("python3 /app/outpost_community.py || true", script)

    def test_only_theme_files_are_served_from_the_custom_folder(self):
        for good in ("/themes/sonar/theme.css", "/themes/my-theme-2/fonts/Font.woff2", "/themes/a/img/bg.min.svg"):
            with self.subTest(path=good):
                self.assertRegex(good, self.theme_pattern)
        bad = (
            "/themes/sonar/.env", "/themes/sonar/.git/config.css", "/themes/My Theme/theme.css",
            "/themes/sonar/notes.txt", "/themes/sonar/script.js", "/themes/sonar/page.html",
            "/themes/theme.css", "/themes/.hidden/theme.css", "/themes/sonar/",
        )
        for path in bad:
            with self.subTest(path=path):
                self.assertNotRegex(path, self.theme_pattern)


class FontLicenseTests(unittest.TestCase):
    def test_every_bundled_font_has_a_license_file(self):
        folder = ROOT / "assets" / "fonts"
        fonts = [p for p in folder.iterdir() if p.suffix.lower() in (".ttf", ".otf", ".woff", ".woff2")]
        licenses = [p for p in folder.iterdir() if re.search(r"(ofl|license|licence)", p.name, re.I)]
        for font in fonts:
            with self.subTest(font=font.name):
                self.assertTrue(licenses, f"{font.name} has no license file next to it")
        if fonts:
            self.assertIn("THIRD_PARTY", "".join(p.name for p in ROOT.iterdir()))


class EnvExampleTests(unittest.TestCase):
    def test_keys_are_recognizable(self):
        for line in read(".env.example").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            with self.subTest(line=line):
                key = line.split("=", 1)[0]
                self.assertRegex(key, r"^(OUTPOST_[A-Z0-9_]+|TZ)$")


class RepositoryHygieneTests(unittest.TestCase):
    def test_no_personal_files_in_the_tree(self):
        self.assertFalse((ROOT / "data" / "weather.json").exists() and not (ROOT / ".git").exists(),
                         "data/weather.json should not be part of a shared copy of the project")

    def test_start_script_has_unix_line_endings(self):
        self.assertNotIn(b"\r", (ROOT / "app" / "start.sh").read_bytes())


if __name__ == "__main__":
    unittest.main()

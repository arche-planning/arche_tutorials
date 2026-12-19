"""Sphinx configuration of the Arche tutorials."""

project = 'Arche'
author = 'Arche contributors'
copyright = '2026, Arche contributors'  # noqa: A001
version = '2.0.0'
release = '2.0.0-rc.1'

extensions = ['myst_parser', 'sphinx_copybutton', 'sphinxcontrib.mermaid']
myst_enable_extensions = ['colon_fence', 'deflist']
myst_heading_anchors = 4
myst_fence_as_directive = ['mermaid']
source_suffix = {'.md': 'markdown'}
root_doc = 'index'

exclude_patterns = ['_build', 'requirements.txt', 'README.md', 'examples/**', '.venv/**']

html_theme = 'sphinx_rtd_theme'
html_title = 'Arche tutorials'
html_theme_options = {
    'navigation_depth': 3,
    'collapse_navigation': False,
    'style_external_links': True,
}
html_context = {
    'display_github': True,
    'github_user': 'arche-planning',
    'github_repo': 'arche_tutorials',
    'github_version': 'main',
    'conf_py_path': '/',
}

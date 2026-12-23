"""Xbotics × 松应科技 ORCA Lab 物理 AI 仿真课程文档配置。"""

project = "ORCA Lab 物理 AI 仿真课程"
author = "Xbotics 具身智能社区 × 松应科技"
copyright = "2026, Xbotics 具身智能社区"
language = "zh_CN"
root_doc = "index"
source_suffix = {".md": "markdown"}

extensions = [
    "myst_parser",
    "sphinx_design",
    "sphinx_copybutton",
]
exclude_patterns = ["_build"]

myst_enable_extensions = [
    "amsmath",
    "attrs_inline",
    "colon_fence",
    "deflist",
    "dollarmath",
    "html_image",
]
myst_heading_anchors = 3
myst_update_mathjax = False
mathjax_path = "mathjax/tex-svg.js"
mathjax3_config = {
    "options": {
        "processHtmlClass": "tex2jax_process|mathjax_process|math|output_area|bd-article",
    }
}
copybutton_prompt_text = r">>> |\.\.\. |\$ |PS> "
copybutton_prompt_is_regexp = True

html_theme = "sphinx_book_theme"
html_title = "ORCA Lab 物理 AI 仿真课程"
html_static_path = ["_static"]
html_css_files = ["site.css"]
html_js_files = ["step-player.js"]
html_context = {"default_mode": "light"}
html_theme_options = {
    "repository_url": "https://github.com/Xbotics-Embodied-AI-club/Xbotics-ORCA-Course",
    "repository_branch": "main",
    "path_to_docs": "docs",
    "use_repository_button": True,
    "navbar_persistent": [],
    "show_toc_level": 2,
    "show_navbar_depth": 2,
    "home_page_in_toc": True,
}

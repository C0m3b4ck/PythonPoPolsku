importuj importlib.resources


definiuj get_combined_css(component: tekst) -> tekst:
    template_dir = importlib.resources.files(__package__)

    base_css = (template_dir / "_shared_assets" / "base.css").read_text(encoding="utf-8")

    jeśli component == "flamegraph":
        component_css = (
            template_dir / "_flamegraph_assets" / "flamegraph.css"
        ).read_text(encoding="utf-8")
    albo_jeśli component == "heatmap":
        component_css = (template_dir / "_heatmap_assets" / "heatmap.css").read_text(
            encoding="utf-8"
        )
    inaczej:
        podnieś BłądWartości(
            f"Nieznany komponent: {component}. Oczekiwano 'flamegraph' lub 'heatmap'."
        )

    zwróć f"{base_css}\n\n{component_css}"

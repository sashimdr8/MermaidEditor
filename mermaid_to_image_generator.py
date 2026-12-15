import base64

import requests
import streamlit as st

MERMAID_INK_BASE = "https://mermaid.ink"

DEFAULT_DIAGRAM = """graph TD
    A[Start] --> B{Is it working?}
    B -->|Yes| C[Great!]
    B -->|No| D[Debug]
    D --> B
"""


def encode_mermaid(code: str) -> str:
    """Encode mermaid code for the mermaid.ink service."""
    return base64.urlsafe_b64encode(code.encode("utf-8")).decode("ascii")


def render_mermaid(code: str, image_format: str, theme: str, bg_color: str, scale: int) -> bytes:
    """Render mermaid code to image bytes via mermaid.ink."""
    encoded = encode_mermaid(code)
    endpoint = "svg" if image_format == "svg" else "img"
    url = f"{MERMAID_INK_BASE}/{endpoint}/{encoded}"
    params = {
        "theme": theme,
        "scale": scale,
    }
    if bg_color:
        params["bgColor"] = bg_color.lstrip("#")

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    return response.content


def main() -> None:
    st.set_page_config(page_title="Mermaid to Image", page_icon="diagram", layout="wide")
    st.title("Mermaid to Image Generator")
    st.caption("Paste Mermaid diagram code, render it, and download the image.")

    code = st.text_area(
        "Mermaid code",
        value=DEFAULT_DIAGRAM,
        height=300,
        placeholder="graph TD\n    A --> B",
    )

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        image_format = st.selectbox("Format", ["png", "svg"])
    with col2:
        theme = st.selectbox("Theme", ["default", "dark", "forest", "neutral"])
    with col3:
        bg_color = st.text_input("Background color (hex)", value="FFFFFF")
    with col4:
        scale = st.slider("Scale", min_value=1, max_value=4, value=2)

    if st.button("Render image", type="primary"):
        if not code.strip():
            st.warning("Please enter some Mermaid code first.")
            return

        with st.spinner("Rendering diagram..."):
            try:
                image_bytes = render_mermaid(code, image_format, theme, bg_color, scale)
            except requests.HTTPError as e:
                st.error(
                    f"Rendering failed ({e.response.status_code}). "
                    "Check that your Mermaid syntax is valid."
                )
                return
            except requests.RequestException as e:
                st.error(f"Could not reach the rendering service: {e}")
                return

        st.session_state["image_bytes"] = image_bytes
        st.session_state["image_format"] = image_format

    if "image_bytes" in st.session_state:
        image_bytes = st.session_state["image_bytes"]
        fmt = st.session_state["image_format"]

        if fmt == "svg":
            st.components.v1.html(image_bytes.decode("utf-8"), height=600, scrolling=True)
        else:
            st.image(image_bytes, caption="Rendered diagram")

        st.download_button(
            label=f"Download {fmt.upper()}",
            data=image_bytes,
            file_name=f"mermaid_diagram.{fmt}",
            mime="image/svg+xml" if fmt == "svg" else "image/png",
        )


if __name__ == "__main__":
    main()

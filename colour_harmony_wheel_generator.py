"""Colour harmony generation using HSV colour-wheel maths."""
import colorsys

def hex_to_rgb(hex_colour):
    text = hex_colour.lstrip("#")
    return tuple(int(text[i:i + 2], 16) / 255 for i in (0, 2, 4))

def rgb_to_hex(rgb):
    return "#" + "".join(f"{round(c * 255):02X}" for c in rgb)

def rotate_hue(hex_colour, degrees):
    r, g, b = hex_to_rgb(hex_colour)
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    h = (h + degrees / 360) % 1.0
    return rgb_to_hex(colorsys.hsv_to_rgb(h, s, v))

HARMONIES = {
    "complementary": [0, 180],
    "analogous": [-30, 0, 30],
    "triadic": [0, 120, 240],
    "split_complementary": [0, 150, 210],
    "tetradic": [0, 90, 180, 270],
    "monochromatic": [0],  # handled specially below
}

def harmony(base, scheme):
    if scheme == "monochromatic":
        r, g, b = hex_to_rgb(base)
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        shades = []
        for factor in (0.4, 0.65, 1.0):
            shades.append(rgb_to_hex(colorsys.hsv_to_rgb(
                h, min(1, s), v * factor)))
        shades.append(rgb_to_hex(colorsys.hsv_to_rgb(h, s * 0.4, 1.0)))
        return shades
    return [rotate_hue(base, angle) for angle in HARMONIES[scheme]]

def luminance(hex_colour):
    def channel(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(c) for c in hex_to_rgb(hex_colour))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b

def contrast_ratio(colour_a, colour_b):
    la, lb = luminance(colour_a), luminance(colour_b)
    lighter, darker = max(la, lb), min(la, lb)
    return (lighter + 0.05) / (darker + 0.05)

def temperature(hex_colour):
    r, g, b = hex_to_rgb(hex_colour)
    h, _, _ = colorsys.rgb_to_hsv(r, g, b)
    degrees = h * 360
    return "warm" if degrees < 75 or degrees > 285 else "cool"

def to_css_variables(colours, prefix="colour"):
    lines = [":root {"]
    for i, colour in enumerate(colours, 1):
        lines.append(f"  --{prefix}-{i}: {colour};")
    lines.append("}")
    return "\n".join(lines)

def best_text_colour(background):
    """Black or white text, whichever contrasts more."""
    return "#000000" if contrast_ratio(background, "#000000") >= \
        contrast_ratio(background, "#FFFFFF") else "#FFFFFF"

def extra_demo():
    print("\nBest text colour per triadic swatch:")
    for colour in harmony("#E63946", "triadic"):
        print(f"  on {colour}: use {best_text_colour(colour)}")

def demo():
    base = "#E63946"
    print(f"Base colour: {base} ({temperature(base)})")
    for scheme in HARMONIES:
        colours = harmony(base, scheme)
        print(f"{scheme:22} {' '.join(colours)}")
    palette = harmony(base, "triadic")
    print("\nContrast of triadic palette vs white / black:")
    for colour in palette:
        print(f"  {colour}: vs white {contrast_ratio(colour, '#FFFFFF'):.2f}"
              f"  vs black {contrast_ratio(colour, '#000000'):.2f}"
              f"  ({temperature(colour)})")
    print("\nCSS export:\n" + to_css_variables(palette, "brand"))
    extra_demo()

if __name__ == "__main__":
    demo()

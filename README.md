# OrbitShot

Generate rotating showcase videos and cover images for 3D models with one click.

## Features

- 🎬 **One-Click Generation** - Select a model, click the button, and the entire workflow completes automatically: lighting, camera setup, rendering, and output
- 📐 **Multiple Aspect Ratios** - Supports 9:16 portrait, 1:1 square, 16:9 landscape for TikTok, Instagram, YouTube and more
- 💡 **Professional Lighting** - Built-in Studio, Dramatic, and Soft three-point lighting presets
- 🔄 **Auto Restore** - Automatically restores the original scene state after rendering
- 🌍 **Bilingual Support** - Automatically switches between Chinese and English based on Blender interface language
- ⚡ **Efficient Output** - Generates both MP4 video and PNG cover image in one go

## Installation

1. Download `OrbitShot.zip`
2. Blender → Edit → Preferences → Add-ons → Install
3. Select the zip file and install
4. Enable OrbitShot

## Usage

1. Select a model in the 3D viewport
2. Open the OrbitShot panel in the right sidebar (press N)
3. Adjust parameters (optional):
   - **Aspect Ratio**: Portrait 9:16 / Square 1:1 / Landscape 16:9
   - **Lighting**: Studio / Dramatic / Soft
   - **Background Color**: Solid color background
   - **Lens**: Camera focal length (24-200mm)
   - **Duration**: Video length in frames (30-300)
   - **Rotations**: Number of full 360° rotations
   - **Output Directory**: File save location
4. Click "Generate Video"

## Output Files

- `orbit_shot_cover.png` - Cover image
- `orbit_shot.mp4` - Rotating showcase video

## Requirements

- Blender 4.2.0 or higher
- Supports Eevee / Cycles rendering
- Windows / macOS / Linux

## License

GPLv3 or later

## Support

- Issues: https://github.com/iiangs/orbitshot/issues
- Website: https://orbitshot.plugins.iiang.cn
- Email: help@iiang.cn

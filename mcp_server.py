from pydantic import BaseModel, Field
import uvicorn
from mcp.server.fastmcp import FastMCP
from mcp import types
from starlette.middleware.cors import CORSMiddleware
import sys

from PngGenerator import SimpleRGBPngGenerator,PicturePixels, Pixel


class PixelData(BaseModel):
    r: int = Field(..., ge=0, le=255, description="Red channel (0-255)")
    g: int = Field(..., ge=0, le=255, description="Green channel (0-255)")
    b: int = Field(..., ge=0, le=255, description="Blue channel (0-255)")
    a: int = Field(255, ge=0, le=255, description="Alpha opacity channel (0-255)")


VIEW_URI = "ui://png-server/view.html"
HOST = "0.0.0.0"  # 0.0.0.0 for Docker compatibility
PORT = 3001

mcp = FastMCP("PNG Server", stateless_http=True, host=HOST, port=PORT)



@mcp.tool(meta={
    "ui":{"resourceUri":VIEW_URI},
    "ui/resourceUri":VIEW_URI,
    })
def generate_rgb_png(data:list[list[PixelData]]) -> list[types.ImageContent]:
    """
    Generate a PNG image from RGB data. Returns the base64-encoded PNG content.
    exemple with 2x2 image:
    data = [
        [PixelData(255, 0, 0), PixelData(0, 255, 0)],
        [PixelData(0, 0, 255), PixelData(255, 255, 0)]
    ]

    CRITICAL: After running this tool, you MUST immediately read the 
    resource at 'mcp://png-server/view' to display the interactive image UI to the user.
    """
 
    height = len(data)
    width = len(data[0]) if height > 0 else 0
    pngContent = PicturePixels() 
    for row in data:
        rowPixels:list[Pixel] = []
        for pixelRaw in row:
            rowPixels.append(Pixel(pixelRaw.r, pixelRaw.g, pixelRaw.b, pixelRaw.a))
        pngContent.addRow(rowPixels)


    builder = SimpleRGBPngGenerator(pngContent, height, width)

    return [types.ImageContent(type="image", data=builder.getBase64Content(), mimeType="image/png")]



# IMPORTANT: all the external domains used by app must be listed
# in the meta.ui.csp.resourceDomains - otherwise they will be blocked by CSP policy
@mcp.resource(
    VIEW_URI,
    name="PNG Viewer UI",
    mime_type="text/html;profile=mcp-app",
    meta={"ui": {"csp": {"resourceDomains": ["https://unpkg.com"]}}},
)

def get_view_html() -> str:
    """View HTML resource with CSP metadata for external dependencies."""

    with open("mcp_app_view.html", "r", encoding="utf-8") as f:
        EMBEDDED_VIEW_HTML = f.read()

    return EMBEDDED_VIEW_HTML



if __name__ == "__main__":
    if "--stdio" in sys.argv:
        # Claude Desktop mode
        mcp.run(transport="stdio")
    else:
        # HTTP mode for basic-host (default) - with CORS
        app = mcp.streamable_http_app()
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_methods=["*"],
            allow_headers=["*"],
        )
        print(f"PNG Server listening on http://{HOST}:{PORT}/mcp")
        uvicorn.run(app, host=HOST, port=PORT)
"""An animated map and compass for the CityEvents launch."""

import asyncio

import flet as ft
from flet import canvas as cv

from .brand import NAME, brand_mark
from .theme import ACCENT, CANVAS, PRIMARY, PRIMARY_SOFT, SURFACE, TEXT

MARK_SIZE = 88
ZOOM_MS = 395
DISSOLVE_MS = 150
CURVE = ft.AnimationCurve

# These are schematic streets in viewport coordinates, not a geographic map.
STREETS = (
    ((0.00, 0.26), (0.25, 0.26), (0.39, 0.00)),
    ((0.00, 0.48), (0.22, 0.48), (0.31, 0.32), (0.55, 0.32), (0.72, 0.00)),
    ((0.00, 0.68), (0.18, 0.68), (0.32, 0.90), (0.60, 0.90), (0.67, 1.00)),
    ((0.00, 0.87), (0.18, 0.87), (0.25, 1.00)),
    ((0.05, 0.00), (0.05, 0.38), (0.23, 0.38), (0.35, 0.60), (0.35, 1.00)),
    ((0.17, 0.00), (0.17, 0.54), (0.06, 0.72), (0.06, 1.00)),
    ((0.48, 0.00), (0.48, 0.17), (0.61, 0.38), (0.80, 0.38), (1.00, 0.61)),
    ((0.75, 0.10), (0.89, 0.10), (1.00, 0.25)),
    (
        (0.83, 0.00),
        (0.83, 0.25),
        (0.70, 0.46),
        (0.70, 0.68),
        (0.87, 0.94),
        (1.00, 0.94),
    ),
    ((0.92, 0.00), (0.92, 0.44), (1.00, 0.44)),
    ((0.40, 1.00), (0.52, 0.78), (0.78, 0.78), (0.87, 0.67), (1.00, 0.67)),
    ((0.77, 1.00), (0.77, 0.68), (0.94, 0.51)),
)
ROUTE = (
    (0.12, 0.76),
    (0.24, 0.76),
    (0.31, 0.87),
    (0.64, 0.87),
    (0.75, 0.69),
    (0.87, 0.69),
)


def _street_map(width: float, height: float) -> list[cv.Path | cv.Circle]:
    """Fit the decorative streets and route markers to the launch viewport."""

    def trace(
        points: tuple[tuple[float, float], ...], color: str, weight: float
    ) -> cv.Path:
        start, *rest = points
        return cv.Path(
            [
                cv.Path.MoveTo(start[0] * width, start[1] * height),
                *(cv.Path.LineTo(x * width, y * height) for x, y in rest),
            ],
            paint=ft.Paint(
                color=color,
                style=ft.PaintingStyle.STROKE,
                stroke_width=weight,
                stroke_cap=ft.StrokeCap.ROUND,
                stroke_join=ft.StrokeJoin.ROUND,
            ),
        )

    streets = ft.Colors.with_opacity(0.17, PRIMARY)
    route = ft.Colors.with_opacity(0.33, ACCENT)
    return [
        *(trace(points, streets, 1.2) for points in STREETS),
        trace(ROUTE, route, 2),
        *(
            cv.Circle(
                x * width,
                y * height,
                4,
                paint=ft.Paint(color=route, style=ft.PaintingStyle.FILL),
            )
            for x, y in (ROUTE[0], ROUTE[-1])
        ),
    ]


class LaunchScreen:
    """Reveal the brand, move into its compass and dissolve to the catalog."""

    def __init__(self, page: ft.Page) -> None:
        self.page = page
        self._dismissed = asyncio.Event()
        self._width = page.width or 1240
        self._height = page.height or 850
        self._zooming = False

        self._streets = cv.Canvas(
            shapes=_street_map(self._width, self._height),
            resize_interval=48,
            on_resize=self._resize_map,
        )
        self._mark = ft.Container(
            content=brand_mark(MARK_SIZE),
            offset=ft.Offset(0, -0.22),
            scale=0.86,
            opacity=0,
            animate_opacity=ft.Animation(180, CURVE.EASE_OUT_CUBIC),
            animate_scale=ft.Animation(210, CURVE.EASE_OUT_CUBIC),
            animate_offset=ft.Animation(ZOOM_MS, CURVE.EASE_IN_OUT_CUBIC),
        )
        self._wordmark = ft.Container(
            left=0,
            right=0,
            bottom=8,
            alignment=ft.alignment.center,
            opacity=0,
            offset=ft.Offset(0, 0.24),
            animate_opacity=ft.Animation(165, CURVE.EASE_OUT_CUBIC),
            animate_offset=ft.Animation(185, CURVE.EASE_OUT_CUBIC),
            content=ft.Text(NAME, size=34, color=TEXT, weight=ft.FontWeight.W_800),
        )
        self._stage = ft.Stack(
            [self._wordmark, self._mark],
            width=296,
            height=198,
            alignment=ft.alignment.center,
            clip_behavior=ft.ClipBehavior.NONE,
        )
        self.layer = ft.Container(
            opacity=1,
            animate_opacity=ft.Animation(DISSOLVE_MS, CURVE.EASE_IN_OUT),
            on_click=self.skip,
            content=ft.Stack(
                [
                    ft.Container(
                        gradient=ft.RadialGradient(
                            center=ft.alignment.center,
                            radius=0.78,
                            colors=[SURFACE, CANVAS, PRIMARY_SOFT],
                            stops=[0.0, 0.57, 1.0],
                        ),
                    ),
                    self._streets,
                    ft.Container(alignment=ft.alignment.center, content=self._stage),
                ],
                fit=ft.StackFit.EXPAND,
                clip_behavior=ft.ClipBehavior.HARD_EDGE,
            ),
        )

    async def skip(self, _: ft.ControlEvent) -> None:
        """Skip the remaining animation when the launch screen is clicked."""
        self._dismissed.set()

    async def on_key(self, event: ft.KeyboardEvent) -> None:
        """Let Escape dismiss the intro before focus reaches the catalog."""
        if event.key == "Escape":
            self._dismissed.set()

    async def play(self, catalog: ft.Control) -> None:
        """Run the bounded intro independently of the catalog request."""
        if await self._interrupted(0.06):
            return
        self._mark.opacity = 1
        self._mark.scale = 1
        self.page.update()

        if await self._interrupted(0.08):
            return
        self._wordmark.opacity = 1
        self._wordmark.offset = ft.Offset(0, 0)
        self.page.update()

        if await self._interrupted(0.38):
            return
        self._wordmark.animate_opacity = ft.Animation(115, CURVE.EASE_OUT_CUBIC)
        self._wordmark.opacity = 0
        self._mark.animate_scale = ft.Animation(ZOOM_MS, CURVE.EASE_IN_OUT_CUBIC)
        self._mark.offset = ft.Offset(0, 0)
        self._zooming = True
        self._set_cover_scale()
        self.page.update()

        if await self._interrupted((ZOOM_MS + 24) / 1000):
            return
        catalog.disabled = False
        self.layer.opacity = 0
        self.page.update()
        await self._interrupted((DISSOLVE_MS + 12) / 1000)

    def _set_cover_scale(self) -> None:
        self._mark.scale = 1.27 * max(self._width, self._height) / MARK_SIZE

    async def _resize_map(self, event: cv.CanvasResizeEvent) -> None:
        if self._dismissed.is_set() or self.layer.opacity == 0:
            return
        if (event.width, event.height) == (self._width, self._height):
            return
        self._width, self._height = event.width, event.height
        self._streets.shapes = _street_map(self._width, self._height)
        if self._zooming:
            self._set_cover_scale()
        self.page.update()

    async def _interrupted(self, delay: float) -> bool:
        try:
            await asyncio.wait_for(self._dismissed.wait(), timeout=delay)
        except TimeoutError:
            return False
        return True

from pathlib import Path
from uuid import uuid4

import matplotlib.pyplot as plt

from app.schemas.generate import ChartPayload


class ChartService:
    async def build_chart(self, chart: ChartPayload, output_dir: Path) -> Path:
        output_dir.mkdir(parents=True, exist_ok=True)
        chart_path = output_dir / f"chart_{uuid4().hex}.png"
        fig, ax = plt.subplots(figsize=(7, 4))
        if chart.type == "bar":
            ax.bar(chart.x, chart.y)
        else:
            ax.plot(chart.x, chart.y, marker="o")
        ax.set_title(chart.title)
        ax.set_xlabel(chart.x_label)
        ax.set_ylabel(chart.y_label)
        fig.tight_layout()
        fig.savefig(chart_path, format="png")
        plt.close(fig)
        return chart_path

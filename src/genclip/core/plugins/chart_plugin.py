"""
Chart slide plugin
"""
from typing import Dict, Any
from pptx.slide import Slide
from pptx.util import Inches
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE
from .base_plugin import BaseSlidePlugin

class ChartSlidePlugin(BaseSlidePlugin):
    def get_slide_type(self) -> str:
        return "chart"
    
    def build_slide(self, slide_data: Dict[str, Any]) -> Slide:
        slide_layout = self.presentation.slide_layouts[6]  # Always use blank layout
        slide = self.presentation.slides.add_slide(slide_layout)
        self._apply_slide_styling(slide, slide_data)
        
        if 'title' in slide_data:
            self._add_custom_textbox(slide, slide_data['title'])
        
        if 'chart' in slide_data:
            self._add_chart(slide, slide_data['chart'])
        
        return slide
    
    def _add_chart(self, slide: Slide, chart_config: Dict[str, Any]):
        """Add chart to slide"""
        chart_type_map = {
            'column': XL_CHART_TYPE.COLUMN_CLUSTERED,
            'bar': XL_CHART_TYPE.BAR_CLUSTERED,
            'line': XL_CHART_TYPE.LINE,
            'pie': XL_CHART_TYPE.PIE
        }
        
        chart_type = chart_type_map.get(chart_config.get('type', 'column'))
        pos = chart_config.get('position', {'x': 1, 'y': 2})
        size = chart_config.get('size', {'width': 8, 'height': 5})
        
        # Create chart data
        chart_data = CategoryChartData()
        chart_data.categories = chart_config['categories']
        
        for series in chart_config['series']:
            chart_data.add_series(series['name'], series['values'])
        
        # Add chart to slide
        chart = slide.shapes.add_chart(
            chart_type, Inches(pos['x']), Inches(pos['y']),
            Inches(size['width']), Inches(size['height']), chart_data
        ).chart
        
        # Set chart title if provided
        if 'title' in chart_config:
            chart.has_title = True
            chart.chart_title.text_frame.text = chart_config['title']
    
    def get_schema(self) -> Dict[str, Any]:
        return {"type": "object", "properties": {"type": {"const": "chart"}}, "required": ["type"]}

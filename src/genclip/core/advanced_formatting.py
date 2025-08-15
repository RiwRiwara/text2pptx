"""
Advanced formatting utilities for comprehensive python-pptx support
"""
from typing import Dict, Any, Optional, List, Union
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR_TYPE
from pptx.enum.dml import MSO_LINE_DASH_STYLE, MSO_FILL_TYPE, MSO_THEME_COLOR_INDEX
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_DATA_LABEL_POSITION
from pptx.slide import Slide
from pptx.shapes.base import BaseShape
from pptx.shapes.autoshape import Shape
from pptx.shapes.connector import Connector
from pptx.shapes.freeform import FreeformBuilder
from pptx.shapes.picture import Picture
from pptx.table import Table
from pptx.chart.data import CategoryChartData, XyChartData, BubbleChartData


class AdvancedFormatter:
    """Enhanced formatting with full python-pptx feature support"""
    
    @staticmethod
    def hex_to_rgb(hex_color: str) -> RGBColor:
        """Convert hex color to RGBColor object"""
        if not hex_color or hex_color == '':
            return RGBColor(0, 0, 0)  # Default to black
        if hex_color.startswith('#'):
            hex_color = hex_color[1:]
        if len(hex_color) != 6:
            return RGBColor(0, 0, 0)  # Default to black for invalid colors
        return RGBColor(
            int(hex_color[0:2], 16),
            int(hex_color[2:4], 16),
            int(hex_color[4:6], 16)
        )
    
    @staticmethod
    def apply_shape_formatting(shape: BaseShape, formatting: Dict[str, Any]):
        """Apply comprehensive formatting to any shape"""
        if not hasattr(shape, 'fill') or not hasattr(shape, 'line'):
            return
            
        # Fill formatting
        if 'fill' in formatting:
            fill_config = formatting['fill']
            if fill_config.get('type') == 'solid':
                shape.fill.solid()
                if 'color' in fill_config:
                    shape.fill.fore_color.rgb = AdvancedFormatter.hex_to_rgb(fill_config['color'])
            elif fill_config.get('type') == 'gradient':
                shape.fill.gradient()
                colors = fill_config.get('colors', ['#ffffff', '#f0f0f0'])
                if len(colors) >= 2:
                    gradient = shape.fill.gradient_stops
                    gradient[0].color.rgb = AdvancedFormatter.hex_to_rgb(colors[0])
                    gradient[1].color.rgb = AdvancedFormatter.hex_to_rgb(colors[1])
            elif fill_config.get('type') == 'pattern':
                shape.fill.patterned()
                if 'fore_color' in fill_config:
                    shape.fill.fore_color.rgb = AdvancedFormatter.hex_to_rgb(fill_config['fore_color'])
                if 'back_color' in fill_config:
                    shape.fill.back_color.rgb = AdvancedFormatter.hex_to_rgb(fill_config['back_color'])
        
        # Line formatting
        if 'line' in formatting:
            line_config = formatting['line']
            if 'color' in line_config:
                shape.line.color.rgb = AdvancedFormatter.hex_to_rgb(line_config['color'])
            if 'width' in line_config:
                shape.line.width = Pt(line_config['width'])
            if 'dash_style' in line_config:
                dash_styles = {
                    'solid': MSO_LINE_DASH_STYLE.SOLID,
                    'dash': MSO_LINE_DASH_STYLE.DASH,
                    'dot': MSO_LINE_DASH_STYLE.DOT,
                    'dash_dot': MSO_LINE_DASH_STYLE.DASH_DOT,
                    'dash_dot_dot': MSO_LINE_DASH_STYLE.DASH_DOT_DOT
                }
                if line_config['dash_style'] in dash_styles:
                    shape.line.dash_style = dash_styles[line_config['dash_style']]
        
        # Shadow formatting
        if 'shadow' in formatting:
            shadow_config = formatting['shadow']
            if shadow_config.get('enabled', False):
                shape.shadow.inherit = False
                if 'color' in shadow_config:
                    shape.shadow.shadow_type = 'outer'
                    # Note: shadow color setting is limited in python-pptx
    
    @staticmethod
    def apply_advanced_text_formatting(text_frame, formatting: Dict[str, Any]):
        """Apply comprehensive text formatting including runs and paragraphs"""
        if 'paragraphs' in formatting:
            # Clear existing paragraphs except the first
            while len(text_frame.paragraphs) > 1:
                text_frame.paragraphs._element.remove(text_frame.paragraphs[-1]._element)
            
            for i, para_config in enumerate(formatting['paragraphs']):
                if i == 0:
                    paragraph = text_frame.paragraphs[0]
                else:
                    paragraph = text_frame.add_paragraph()
                
                # Clear existing runs
                paragraph.clear()
                
                # Add runs
                if 'runs' in para_config:
                    for run_config in para_config['runs']:
                        run = paragraph.add_run()
                        run.text = run_config.get('text', '')
                        
                        # Apply run formatting
                        if 'font_size' in run_config:
                            run.font.size = Pt(run_config['font_size'])
                        if 'font_name' in run_config:
                            run.font.name = run_config['font_name']
                        if 'bold' in run_config:
                            run.font.bold = run_config['bold']
                        if 'italic' in run_config:
                            run.font.italic = run_config['italic']
                        if 'underline' in run_config:
                            run.font.underline = run_config['underline']
                        if 'color' in run_config:
                            run.font.color.rgb = AdvancedFormatter.hex_to_rgb(run_config['color'])
                        if 'hyperlink' in run_config:
                            run.hyperlink.address = run_config['hyperlink']
                else:
                    # Simple text
                    paragraph.text = para_config.get('text', '')
                
                # Apply paragraph formatting
                if 'alignment' in para_config:
                    alignments = {
                        'left': PP_ALIGN.LEFT,
                        'center': PP_ALIGN.CENTER,
                        'right': PP_ALIGN.RIGHT,
                        'justify': PP_ALIGN.JUSTIFY
                    }
                    paragraph.alignment = alignments.get(para_config['alignment'], PP_ALIGN.LEFT)
                
                if 'line_spacing' in para_config:
                    paragraph.line_spacing = para_config['line_spacing']
                
                if 'space_before' in para_config:
                    paragraph.space_before = Pt(para_config['space_before'])
                
                if 'space_after' in para_config:
                    paragraph.space_after = Pt(para_config['space_after'])
        
        # Text frame properties
        if 'auto_size' in formatting:
            auto_size_map = {
                'none': MSO_AUTO_SIZE.NONE,
                'shape_to_fit_text': MSO_AUTO_SIZE.SHAPE_TO_FIT_TEXT,
                'text_to_fit_shape': MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
            }
            if formatting['auto_size'] in auto_size_map:
                text_frame.auto_size = auto_size_map[formatting['auto_size']]
        
        if 'vertical_anchor' in formatting:
            anchor_map = {
                'top': MSO_ANCHOR.TOP,
                'middle': MSO_ANCHOR.MIDDLE,
                'bottom': MSO_ANCHOR.BOTTOM
            }
            if formatting['vertical_anchor'] in anchor_map:
                text_frame.vertical_anchor = anchor_map[formatting['vertical_anchor']]
        
        if 'margin_left' in formatting:
            text_frame.margin_left = Inches(formatting['margin_left'])
        if 'margin_right' in formatting:
            text_frame.margin_right = Inches(formatting['margin_right'])
        if 'margin_top' in formatting:
            text_frame.margin_top = Inches(formatting['margin_top'])
        if 'margin_bottom' in formatting:
            text_frame.margin_bottom = Inches(formatting['margin_bottom'])


class ShapeFactory:
    """Factory for creating advanced shapes"""
    
    @staticmethod
    def create_autoshape(slide: Slide, shape_config: Dict[str, Any]) -> Shape:
        """Create AutoShape with specified type"""
        shape_types = {
            'rectangle': MSO_SHAPE.RECTANGLE,
            'oval': MSO_SHAPE.OVAL,
            'triangle': MSO_SHAPE.ISOSCELES_TRIANGLE,
            'diamond': MSO_SHAPE.DIAMOND,
            'pentagon': MSO_SHAPE.REGULAR_PENTAGON,
            'hexagon': MSO_SHAPE.HEXAGON,
            'octagon': MSO_SHAPE.OCTAGON,
            'star_5': MSO_SHAPE.STAR_5_POINT,
            'star_6': MSO_SHAPE.STAR_6_POINT,
            'arrow_right': MSO_SHAPE.RIGHT_ARROW,
            'arrow_left': MSO_SHAPE.LEFT_ARROW,
            'arrow_up': MSO_SHAPE.UP_ARROW,
            'arrow_down': MSO_SHAPE.DOWN_ARROW,
            'callout_1': MSO_SHAPE.RECTANGULAR_CALLOUT,
            'callout_2': MSO_SHAPE.ROUNDED_RECTANGULAR_CALLOUT,
            'cloud': MSO_SHAPE.CLOUD_CALLOUT
        }
        
        shape_type = shape_types.get(shape_config.get('type', 'rectangle'), MSO_SHAPE.RECTANGLE)
        pos = shape_config.get('position', {'x': 1, 'y': 1})
        size = shape_config.get('size', {'width': 2, 'height': 1})
        
        shape = slide.shapes.add_shape(
            shape_type,
            Inches(pos['x']), Inches(pos['y']),
            Inches(size['width']), Inches(size['height'])
        )
        
        # Apply formatting
        if 'formatting' in shape_config:
            AdvancedFormatter.apply_shape_formatting(shape, shape_config['formatting'])
        
        # Add text if specified
        if 'text' in shape_config:
            if hasattr(shape, 'text_frame'):
                if isinstance(shape_config['text'], str):
                    shape.text_frame.text = shape_config['text']
                elif isinstance(shape_config['text'], dict):
                    AdvancedFormatter.apply_advanced_text_formatting(
                        shape.text_frame, shape_config['text']
                    )
        
        return shape
    
    @staticmethod
    def create_connector(slide: Slide, connector_config: Dict[str, Any]) -> Connector:
        """Create connector between shapes or points"""
        connector_types = {
            'straight': MSO_CONNECTOR_TYPE.STRAIGHT,
            'elbow': MSO_CONNECTOR_TYPE.ELBOW,
            'curved': MSO_CONNECTOR_TYPE.CURVED
        }
        
        connector_type = connector_types.get(
            connector_config.get('type', 'straight'), 
            MSO_CONNECTOR_TYPE.STRAIGHT
        )
        
        start_pos = connector_config.get('start', {'x': 1, 'y': 1})
        end_pos = connector_config.get('end', {'x': 3, 'y': 3})
        
        connector = slide.shapes.add_connector(
            connector_type,
            Inches(start_pos['x']), Inches(start_pos['y']),
            Inches(end_pos['x']), Inches(end_pos['y'])
        )
        
        # Apply formatting
        if 'formatting' in connector_config:
            AdvancedFormatter.apply_shape_formatting(connector, connector_config['formatting'])
        
        return connector
    
    @staticmethod
    def create_freeform(slide: Slide, freeform_config: Dict[str, Any]) -> Shape:
        """Create freeform shape from points"""
        points = freeform_config.get('points', [])
        if len(points) < 2:
            raise ValueError("Freeform shape requires at least 2 points")
        
        builder = slide.shapes.build_freeform(Inches(points[0]['x']), Inches(points[0]['y']))
        
        for point in points[1:]:
            builder.add_line_to(Inches(point['x']), Inches(point['y']))
        
        if freeform_config.get('closed', True):
            builder.close()
        
        shape = builder.convert_to_shape()
        
        # Apply formatting
        if 'formatting' in freeform_config:
            AdvancedFormatter.apply_shape_formatting(shape, freeform_config['formatting'])
        
        return shape


class TableFactory:
    """Factory for creating and formatting tables"""
    
    @staticmethod
    def create_table(slide: Slide, table_config: Dict[str, Any]) -> Table:
        """Create a fully formatted table"""
        rows = table_config.get('rows', 2)
        cols = table_config.get('cols', 2)
        pos = table_config.get('position', {'x': 1, 'y': 1})
        size = table_config.get('size', {'width': 6, 'height': 3})
        
        table_shape = slide.shapes.add_table(
            rows, cols,
            Inches(pos['x']), Inches(pos['y']),
            Inches(size['width']), Inches(size['height'])
        )
        
        table = table_shape.table
        
        # Set data
        if 'data' in table_config:
            data = table_config['data']
            for row_idx, row_data in enumerate(data):
                if row_idx >= rows:
                    break
                for col_idx, cell_data in enumerate(row_data):
                    if col_idx >= cols:
                        break
                    
                    cell = table.cell(row_idx, col_idx)
                    
                    if isinstance(cell_data, str):
                        cell.text = cell_data
                    elif isinstance(cell_data, dict):
                        cell.text = cell_data.get('text', '')
                        
                        # Apply cell formatting
                        if 'formatting' in cell_data:
                            TableFactory._apply_cell_formatting(cell, cell_data['formatting'])
        
        # Apply table-wide formatting
        if 'formatting' in table_config:
            TableFactory._apply_table_formatting(table, table_config['formatting'])
        
        return table
    
    @staticmethod
    def _apply_cell_formatting(cell, formatting: Dict[str, Any]):
        """Apply formatting to a table cell"""
        # Fill formatting
        if 'fill_color' in formatting:
            cell.fill.solid()
            cell.fill.fore_color.rgb = AdvancedFormatter.hex_to_rgb(formatting['fill_color'])
        
        # Text formatting
        if 'text' in formatting:
            AdvancedFormatter.apply_advanced_text_formatting(
                cell.text_frame, formatting['text']
            )
    
    @staticmethod
    def _apply_table_formatting(table: Table, formatting: Dict[str, Any]):
        """Apply formatting to entire table"""
        # Column widths
        if 'column_widths' in formatting:
            for col_idx, width in enumerate(formatting['column_widths']):
                if col_idx < len(table.columns):
                    table.columns[col_idx].width = Inches(width)
        
        # Row heights
        if 'row_heights' in formatting:
            for row_idx, height in enumerate(formatting['row_heights']):
                if row_idx < len(table.rows):
                    table.rows[row_idx].height = Inches(height)


class ChartFactory:
    """Factory for creating comprehensive charts"""
    
    @staticmethod
    def create_chart(slide: Slide, chart_config: Dict[str, Any]):
        """Create chart with full feature support"""
        chart_types = {
            'column': XL_CHART_TYPE.COLUMN_CLUSTERED,
            'column_stacked': XL_CHART_TYPE.COLUMN_STACKED,
            'column_stacked_100': XL_CHART_TYPE.COLUMN_STACKED_100,
            'bar': XL_CHART_TYPE.BAR_CLUSTERED,
            'bar_stacked': XL_CHART_TYPE.BAR_STACKED,
            'bar_stacked_100': XL_CHART_TYPE.BAR_STACKED_100,
            'line': XL_CHART_TYPE.LINE,
            'line_markers': XL_CHART_TYPE.LINE_MARKERS,
            'line_stacked': XL_CHART_TYPE.LINE_STACKED,
            'pie': XL_CHART_TYPE.PIE,
            'pie_exploded': XL_CHART_TYPE.PIE_EXPLODED,
            'doughnut': XL_CHART_TYPE.DOUGHNUT,
            'area': XL_CHART_TYPE.AREA,
            'area_stacked': XL_CHART_TYPE.AREA_STACKED,
            'area_stacked_100': XL_CHART_TYPE.AREA_STACKED_100,
            'scatter': XL_CHART_TYPE.XY_SCATTER,
            'scatter_smooth': XL_CHART_TYPE.XY_SCATTER_SMOOTH,
            'scatter_smooth_no_markers': XL_CHART_TYPE.XY_SCATTER_SMOOTH_NO_MARKERS,
            'bubble': XL_CHART_TYPE.BUBBLE,
            'radar': XL_CHART_TYPE.RADAR,
            'radar_filled': XL_CHART_TYPE.RADAR_FILLED
        }
        
        chart_type = chart_types.get(chart_config.get('type', 'column'))
        pos = chart_config.get('position', {'x': 1, 'y': 1})
        size = chart_config.get('size', {'width': 6, 'height': 4})
        
        # Create chart data based on type
        if chart_config.get('type', '').startswith('scatter') or chart_config.get('type') == 'bubble':
            chart_data = XyChartData()
            # Handle XY data format
            for series in chart_config.get('series', []):
                xy_series = chart_data.add_series(series.get('name', 'Series'))
                for point in series.get('data', []):
                    if isinstance(point, dict) and 'x' in point and 'y' in point:
                        xy_series.add_data_point(point['x'], point['y'])
        else:
            chart_data = CategoryChartData()
            chart_data.categories = chart_config.get('categories', [])
            
            for series in chart_config.get('series', []):
                chart_data.add_series(series.get('name', 'Series'), series.get('values', []))
        
        # Add chart to slide
        chart_shape = slide.shapes.add_chart(
            chart_type,
            Inches(pos['x']), Inches(pos['y']),
            Inches(size['width']), Inches(size['height']),
            chart_data
        )
        
        chart = chart_shape.chart
        
        # Apply chart formatting
        if 'formatting' in chart_config:
            ChartFactory._apply_chart_formatting(chart, chart_config['formatting'])
        
        return chart_shape
    
    @staticmethod
    def _apply_chart_formatting(chart, formatting: Dict[str, Any]):
        """Apply comprehensive chart formatting"""
        # Chart title
        if 'title' in formatting:
            chart.has_title = True
            chart.chart_title.text_frame.text = formatting['title']
        
        # Legend
        if 'legend' in formatting:
            legend_config = formatting['legend']
            if legend_config.get('enabled', True):
                chart.has_legend = True
                legend_positions = {
                    'bottom': XL_LEGEND_POSITION.BOTTOM,
                    'corner': XL_LEGEND_POSITION.CORNER,
                    'custom': XL_LEGEND_POSITION.CUSTOM,
                    'left': XL_LEGEND_POSITION.LEFT,
                    'right': XL_LEGEND_POSITION.RIGHT,
                    'top': XL_LEGEND_POSITION.TOP
                }
                if 'position' in legend_config:
                    chart.legend.position = legend_positions.get(
                        legend_config['position'], XL_LEGEND_POSITION.RIGHT
                    )
            else:
                chart.has_legend = False
        
        # Data labels
        if 'data_labels' in formatting:
            data_labels_config = formatting['data_labels']
            if data_labels_config.get('enabled', False):
                for series in chart.series:
                    series.has_data_labels = True
                    if 'position' in data_labels_config:
                        positions = {
                            'center': XL_DATA_LABEL_POSITION.CENTER,
                            'inside_end': XL_DATA_LABEL_POSITION.INSIDE_END,
                            'inside_base': XL_DATA_LABEL_POSITION.INSIDE_BASE,
                            'outside_end': XL_DATA_LABEL_POSITION.OUTSIDE_END
                        }
                        if data_labels_config['position'] in positions:
                            series.data_labels.position = positions[data_labels_config['position']]

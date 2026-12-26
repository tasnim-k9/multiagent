import re
from fpdf import FPDF
from datetime import datetime

class PDFReport(FPDF):
    def header(self):
        # Header banner
        self.set_fill_color(30, 41, 59) # Slate dark
        self.rect(0, 0, 210, 15, 'F')
        self.set_font("Helvetica", "B", 8)
        self.set_text_color(148, 163, 184) # Light slate
        self.set_xy(10, 5)
        self.cell(190, 5, "NEXUSRESEARCH | AUTONOMOUS MULTI-AGENT INTELLIGENCE REPORT", 0, 0, "R")
        self.ln(12)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(148, 163, 184)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}} | Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}", 0, 0, "C")

def sanitize_text(text: str) -> str:
    """Sanitize utf-8 characters to standard latin-1 compatible characters for fpdf."""
    replacements = {
        '—': '-',
        '–': '-',
        '“': '"',
        '”': '"',
        '‘': "'",
        '’': "'",
        '•': '*',
        '…': '...',
        '₹': 'INR ',
        '€': 'EUR ',
        '£': 'GBP ',
        '→': '->',
        '←': '<-',
        '≤': '<=',
        '≥': '>=',
        '≠': '!=',
        '\t': ' ',
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text.encode('latin-1', 'replace').decode('latin-1')

def render_table_block(pdf: FPDF, rows: list):
    """Render a robust multi-column markdown table without cell overflow crashes."""
    if not rows:
        return
    
    # Filter valid non-empty rows
    valid_rows = [r for r in rows if len(r) > 0]
    if not valid_rows:
        return
        
    num_cols = max(len(r) for r in valid_rows)
    if num_cols == 0:
        return
        
    page_width = 190.0
    col_width = max(page_width / num_cols, 20.0)
    row_height = 6.0
    
    pdf.ln(2)
    
    # Header
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_fill_color(79, 70, 229)
    pdf.set_text_color(255, 255, 255)
    
    header = valid_rows[0]
    for c_idx in range(num_cols):
        val = header[c_idx] if c_idx < len(header) else ""
        clean_val = sanitize_text(val)[:28]
        pdf.cell(col_width, row_height + 1, clean_val, 1, 0, 'C', True)
    pdf.ln()
    
    # Body rows
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(30, 41, 59)
    fill = False
    
    for row in valid_rows[1:]:
        pdf.set_fill_color(248, 250, 252) if fill else pdf.set_fill_color(255, 255, 255)
        for c_idx in range(num_cols):
            val = row[c_idx] if c_idx < len(row) else ""
            clean_val = sanitize_text(val)[:32]
            pdf.cell(col_width, row_height, clean_val, 1, 0, 'L', True)
        pdf.ln()
        fill = not fill
        
    pdf.ln(3)

def generate_pdf_report(topic: str, report_markdown: str) -> bytes:
    pdf = PDFReport()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    
    # Title Block
    pdf.set_fill_color(241, 245, 249)
    pdf.set_draw_color(203, 213, 225)
    pdf.rect(10, 18, 190, 26, 'DF')
    
    pdf.set_y(22)
    pdf.set_font("Helvetica", "B", 15)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(190, 8, sanitize_text(f"Research Dossier: {topic[:50]}"), ln=True, align='L')
    
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(190, 6, sanitize_text(f"Multi-Agent Intelligence Synthesis | Date: {datetime.now().strftime('%B %d, %Y')}"), ln=True, align='L')
    
    pdf.ln(12)
    
    lines = report_markdown.split('\n')
    in_table = False
    table_rows = []
    
    for raw_line in lines:
        line = sanitize_text(raw_line.strip())
        
        # Table detection
        if line.startswith('|') and line.endswith('|'):
            if '---' in line or ':---' in line:
                continue
            cols = [c.strip() for c in line.split('|')[1:-1]]
            if any(cols):
                table_rows.append(cols)
                in_table = True
                continue
        else:
            if in_table and table_rows:
                render_table_block(pdf, table_rows)
                table_rows = []
                in_table = False
        
        # Skip code / mermaid block markers
        if line.startswith('```'):
            continue
            
        # Headers
        if line.startswith('# '):
            pdf.ln(4)
            pdf.set_font("Helvetica", "B", 12)
            pdf.set_text_color(79, 70, 229)
            pdf.cell(190, 7, line.replace('# ', '').strip(), ln=True)
            pdf.set_draw_color(79, 70, 229)
            pdf.line(10, pdf.get_y(), 200, pdf.get_y())
            pdf.ln(2)
        elif line.startswith('## '):
            pdf.ln(3)
            pdf.set_font("Helvetica", "B", 11)
            pdf.set_text_color(30, 41, 59)
            pdf.cell(190, 6, line.replace('## ', '').strip(), ln=True)
            pdf.ln(1)
        elif line.startswith('### '):
            pdf.ln(2)
            pdf.set_font("Helvetica", "B", 10)
            pdf.set_text_color(51, 65, 85)
            pdf.cell(190, 5, line.replace('### ', '').strip(), ln=True)
        elif line.startswith('- ') or line.startswith('* '):
            clean_item = re.sub(r'\*\*(.*?)\*\*', r'\1', line[2:]).strip()
            if clean_item:
                pdf.set_font("Helvetica", "", 9)
                pdf.set_text_color(51, 65, 85)
                pdf.multi_cell(190, 5, f"-  {clean_item}")
        elif line:
            clean_p = re.sub(r'\*\*(.*?)\*\*', r'\1', line).strip()
            if clean_p:
                pdf.set_font("Helvetica", "", 9)
                pdf.set_text_color(51, 65, 85)
                pdf.multi_cell(190, 5, clean_p)
                pdf.ln(1)
        else:
            pdf.ln(1)
            
    if in_table and table_rows:
        render_table_block(pdf, table_rows)

    return bytes(pdf.output())

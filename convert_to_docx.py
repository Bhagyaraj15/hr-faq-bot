"""
Convert Markdown documentation files to Word (.docx) format
"""
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
import re
import os

def md_to_docx(md_path, docx_path):
    """Convert a markdown file to Word document"""
    
    # Read markdown content
    with open(md_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Create Word document
    doc = Document()
    
    # Set up styles
    style = doc.styles['Normal']
    style.font.name = 'Calibri'
    style.font.size = Pt(11)
    
    # Process markdown line by line
    lines = content.split('\n')
    in_code_block = False
    code_content = []
    in_table = False
    table_rows = []
    
    i = 0
    while i < len(lines):
        line = lines[i]
        
        # Handle code blocks
        if line.startswith('```'):
            if in_code_block:
                # End code block - add as formatted text
                para = doc.add_paragraph()
                para.style = 'Normal'
                for code_line in code_content:
                    run = para.add_run(code_line + '\n')
                    run.font.name = 'Consolas'
                    run.font.size = Pt(9)
                code_content = []
                in_code_block = False
            else:
                in_code_block = True
            i += 1
            continue
        
        if in_code_block:
            code_content.append(line)
            i += 1
            continue
        
        # Handle tables
        if '|' in line and line.strip().startswith('|'):
            if not in_table:
                in_table = True
                table_rows = []
            # Parse table row
            cells = [c.strip() for c in line.split('|')[1:-1]]
            if not all(c.replace('-', '').replace(':', '') == '' for c in cells):  # Skip separator rows
                table_rows.append(cells)
            i += 1
            continue
        elif in_table:
            # End of table - create Word table
            if table_rows:
                num_cols = max(len(row) for row in table_rows)
                table = doc.add_table(rows=len(table_rows), cols=num_cols)
                table.style = 'Table Grid'
                for row_idx, row_data in enumerate(table_rows):
                    for col_idx, cell_text in enumerate(row_data):
                        if col_idx < num_cols:
                            table.rows[row_idx].cells[col_idx].text = cell_text
                doc.add_paragraph()
            in_table = False
            table_rows = []
            # Don't increment i, process current line
            continue
        
        # Handle headers
        if line.startswith('# '):
            doc.add_heading(line[2:], level=0)
        elif line.startswith('## '):
            doc.add_heading(line[3:], level=1)
        elif line.startswith('### '):
            doc.add_heading(line[4:], level=2)
        elif line.startswith('#### '):
            doc.add_heading(line[5:], level=3)
        # Handle horizontal rules
        elif line.strip() == '---':
            para = doc.add_paragraph('_' * 50)
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        # Handle bullet points
        elif line.strip().startswith('- ') or line.strip().startswith('* '):
            text = line.strip()[2:]
            para = doc.add_paragraph(text, style='List Bullet')
        elif re.match(r'^\d+\. ', line.strip()):
            text = re.sub(r'^\d+\. ', '', line.strip())
            para = doc.add_paragraph(text, style='List Number')
        # Handle empty lines
        elif line.strip() == '':
            doc.add_paragraph()
        # Handle regular text
        else:
            # Clean up markdown formatting
            text = line
            text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)  # Bold
            text = re.sub(r'\*(.+?)\*', r'\1', text)  # Italic
            text = re.sub(r'`(.+?)`', r'\1', text)  # Code
            text = re.sub(r'\[(.+?)\]\(.+?\)', r'\1', text)  # Links
            text = re.sub(r'!\[.+?\]\(.+?\)', '[Image]', text)  # Images
            doc.add_paragraph(text)
        
        i += 1
    
    # Handle any remaining table
    if in_table and table_rows:
        num_cols = max(len(row) for row in table_rows)
        table = doc.add_table(rows=len(table_rows), cols=num_cols)
        table.style = 'Table Grid'
        for row_idx, row_data in enumerate(table_rows):
            for col_idx, cell_text in enumerate(row_data):
                if col_idx < num_cols:
                    table.rows[row_idx].cells[col_idx].text = cell_text
    
    # Save document
    doc.save(docx_path)
    print(f"Created: {docx_path}")

# Convert both files
base_path = r"C:\Users\Admin\.gemini\antigravity\brain\74d6e6bd-6517-4663-8590-61428323cb7f"
output_path = r"C:\Users\Admin\.gemini\antigravity\scratch\hr-faq-bot"

md_to_docx(
    os.path.join(base_path, "PROJECT_DOCUMENTATION.md"),
    os.path.join(output_path, "PROJECT_DOCUMENTATION.docx")
)

md_to_docx(
    os.path.join(base_path, "TECHNICAL_REPORT.md"),
    os.path.join(output_path, "TECHNICAL_REPORT.docx")
)

print("\nBoth files converted successfully!")
print(f"Files saved to: {output_path}")

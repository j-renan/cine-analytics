from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from fpdf import FPDF
from io import BytesIO

class CinePDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 20)
        self.set_text_color(139, 0, 0)
        self.cell(0, 10, 'Relatório CineAnalytics', 0, 1, 'C')
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Página {self.page_no()}', 0, 0, 'C')

def gerar_excel(filmes):
    wb = Workbook()
    ws = wb.active
    ws.title = "Lista de Filmes"
    
    cabecalhos = ["Título", "Gênero", "Duração", "Nota"]
    ws.append(cabecalhos)
    
    for filme in filmes:
        ws.append([filme['titulo'], filme['generos'], filme['duracao'], filme['nota_media']])
    
    saida = BytesIO()
    wb.save(saida)
    saida.seek(0)
    return saida

def gerar_pdf(filmes, estatisticas):
    pdf = CinePDF()
    pdf.add_page()
    
    # Estatísticas
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, f"Total de Filmes: {estatisticas['quantidade']}", 0, 1)
    pdf.cell(0, 10, f"Tempo Total: {estatisticas['tempo_total']} min", 0, 1)
    pdf.cell(0, 10, f"Gênero Favorito: {estatisticas['genero_favorito']}", 0, 1)
    pdf.ln(10)
    
    # Lista
    pdf.set_font('Arial', 'B', 10)
    pdf.cell(120, 10, 'Título', 1)
    pdf.cell(40, 10, 'Duração', 1)
    pdf.cell(30, 10, 'Nota', 1, 1)
    
    pdf.set_font('Arial', '', 9)
    for filme in filmes:
        pdf.cell(120, 10, str(filme['titulo'])[:50], 1)
        pdf.cell(40, 10, f"{filme['duracao']} min", 1)
        pdf.cell(30, 10, str(filme['nota_media']), 1, 1)
        
    return BytesIO(pdf.output())

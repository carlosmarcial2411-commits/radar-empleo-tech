"""Configuración del recolector."""

BASE_URL = "https://www.getonbrd.com/api/v0"

# Categorías tecnológicas de Get on Board que entran en el análisis.
CATEGORIAS = {
    "programacion": "Programación",
    "data-science-analytics": "Data / Analytics",
    "machine-learning-ai": "Machine Learning & AI",
    "sysadmin-devops-qa": "SysAdmin / DevOps / QA",
    "desarrollo-mobile": "Desarrollo Mobile",
    "cybersecurity": "Cybersecurity",
    "technical-support": "Technical Support",
}

POR_PAGINA = 100
# Get on Board permite 20 pedidos cada 5 segundos por IP; con 0,5 s quedamos muy por debajo.
PAUSA_ENTRE_PEDIDOS = 0.5
REINTENTOS = 3
USER_AGENT = "radar-empleo-tech/1.0 (+https://github.com/carlosmarcial2411-commits/radar-empleo-tech)"

# Mínimo de ofertas con sueldo para mostrar el sueldo de un grupo.
MINIMO_PARA_SUELDO = 8

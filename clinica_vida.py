from flask import Flask, render_template, request, redirect, url_for, jsonify
from datetime import datetime, timedelta

# Inicializa a aplicação Flask
clinica_vida = Flask(__name__)   

# --- DADOS EM MEMÓRIA ---
# Usaremos listas em memória para simular um banco de dados.

# Adicionando um ID para cada paciente para facilitar a referência
next_paciente_id = 3
pacientes = [
    {"id": 1, "nome": "João da Silva", "idade": 34, "telefone": "(79) 99988-7766", "data_cadastro": "2024-05-10"},
    {"id": 2, "nome": "Maria Oliveira", "idade": 45, "telefone": "(79) 98877-6655", "data_cadastro": "2024-05-12"}
]

next_agendamento_id = 3
agendamentos = [
    {"id": 1, "paciente_id": 1, "medico_id": 1, "data": "2024-05-19", "hora": "10:30", "especialidade": "Clínico Geral"},
    {"id": 2, "paciente_id": 2, "medico_id": 2, "data": "2024-05-22", "hora": "14:00", "especialidade": "Cardiologia"}
]

next_medico_id = 3
medicos = [
    {"id": 1, "nome": "Dr. Carlos Andrade", "especialidade": "Clínico Geral", "crm": "SE 12345"},
    {"id": 2, "nome": "Dra. Ana Souza", "especialidade": "Cardiologia", "crm": "SE 54321"}
]

next_exame_id = 3
exames = [
    {"id": 1, "paciente_id": 1, "medico_id": 2, "tipo_exame": "Eletrocardiograma", "data_solicitacao": "2024-05-22", "status": "Aguardando Resultado"},
    {"id": 2, "paciente_id": 2, "medico_id": 1, "tipo_exame": "Hemograma Completo", "data_solicitacao": "2024-05-21", "status": "Concluído"}
]

next_atendimento_id = 1
atendimentos = [
    # Exemplo de atendimento inicial
    {"id": 1, "paciente_id": 1, "medico_id": 1, "data_atendimento": "2024-05-21", "anotacoes_evolucao": "Paciente apresentou melhora no quadro geral. Pressão arterial estável. Manter medicação."}
]

# --- FUNÇÕES AUXILIARES ---
def get_data_atual():
    """Retorna a data atual no formato YYYY-MM-DD."""
    return datetime.now().strftime('%Y-%m-%d')

# Rota para a página principal (listar pacientes e cadastrar)
@clinica_vida.route('/')
def index():
    # Reutiliza a função de renderização, passando a lista completa de pacientes
    return render_pacientes_page(pacientes)

def render_pacientes_page(lista_pacientes, termo_busca=None):
    """Função auxiliar para renderizar a página de pacientes com estatísticas."""
    # Lógica para encontrar o mais novo e o mais velho
    mais_novos = []
    mais_velhos = []
    total = len(lista_pacientes)
    media = 0

    if lista_pacientes:
        soma_idades = sum(p['idade'] for p in lista_pacientes)
        media = soma_idades / total if total > 0 else 0
        idade_minima = min(p['idade'] for p in lista_pacientes)
        idade_maxima = max(p['idade'] for p in lista_pacientes)
        mais_novos = [p for p in lista_pacientes if p['idade'] == idade_minima]
        mais_velhos = [p for p in lista_pacientes if p['idade'] == idade_maxima]

    return render_template('index.html',
                           pacientes=lista_pacientes,
                           termo_busca=termo_busca,
                           total=total,
                           media=media,
                           mais_novos=mais_novos,
                           mais_velhos=mais_velhos)

# Rota para lidar com o cadastro de um novo paciente
@clinica_vida.route('/cadastrar', methods=['POST'])
def cadastrar():
    global next_paciente_id
    try:
        nome = request.form['nome'].strip()
        idade = int(request.form['idade'])
        telefone = request.form['telefone'].strip()

        if nome: # Validação simples para não ter nome vazio
            novo_paciente = {"id": next_paciente_id, "nome": nome, "idade": idade, "telefone": telefone, "data_cadastro": get_data_atual()}
            pacientes.append(novo_paciente)
            next_paciente_id += 1

    except (ValueError, KeyError):
        # Ignora o erro se os dados do formulário estiverem incorretos
        pass
    
    # Redireciona de volta para a página principal após o cadastro
    return redirect(url_for('index'))

# Rota para buscar pacientes (exemplo)
@clinica_vida.route('/buscar')
def buscar():
    # Pega o termo de busca da URL (ex: /buscar?termo=Maria)
    termo = request.args.get('termo', '').lower()
    encontrados = []
    if termo:
        encontrados = [p for p in pacientes if termo in p['nome'].lower()]
    return render_pacientes_page(encontrados, termo_busca=termo)

# --- ROTA DE DETALHES DO PACIENTE (COM HISTÓRICO) ---
@clinica_vida.route('/paciente/<int:paciente_id>')
def paciente_detalhe(paciente_id):
    # Encontra o paciente pelo ID
    paciente = next((p for p in pacientes if p['id'] == paciente_id), None)
    if not paciente:
        return "Paciente não encontrado", 404

    # Filtra o histórico de atendimentos, agendamentos e exames para este paciente
    historico_atendimentos = sorted([a for a in atendimentos if a['paciente_id'] == paciente_id], key=lambda x: x['data_atendimento'], reverse=True)
    paciente_agendamentos = [ag for ag in agendamentos if ag['paciente_id'] == paciente_id]
    paciente_exames = [ex for ex in exames if ex['paciente_id'] == paciente_id]

    # Mapas para exibir nomes em vez de IDs
    medicos_map = {m["id"]: m["nome"] for m in medicos}

    return render_template('paciente_detalhe.html', 
                           paciente=paciente, 
                           historico=historico_atendimentos,
                           agendamentos=paciente_agendamentos,
                           exames=paciente_exames,
                           medicos=medicos,
                           medicos_map=medicos_map)

@clinica_vida.route('/paciente/<int:paciente_id>/registrar_atendimento', methods=['POST'])
def registrar_atendimento(paciente_id):
    global next_atendimento_id
    try:
        novo_atendimento = {
            "id": next_atendimento_id,
            "paciente_id": paciente_id,
            "medico_id": int(request.form['medico_id']),
            "data_atendimento": request.form['data_atendimento'],
            "anotacoes_evolucao": request.form['anotacoes_evolucao'].strip()
        }
        atendimentos.append(novo_atendimento)
        next_atendimento_id += 1
    except (ValueError, KeyError):
        pass # Ignora erros
    return redirect(url_for('paciente_detalhe', paciente_id=paciente_id))

# --- ROTAS DE AGENDAMENTO ---
@clinica_vida.route('/agendamentos')
def listar_agendamentos():
    # Mapeia IDs de paciente para nomes para exibição no template
    # Adicionado mapa de médicos também
    pacientes_map = {p["id"]: p["nome"] for p in pacientes}
    medicos_map = {m["id"]: m["nome"] for m in medicos}
    return render_template('agendamentos.html', 
                           agendamentos=agendamentos, 
                           pacientes=pacientes, 
                           medicos=medicos,
                           pacientes_map=pacientes_map,
                           medicos_map=medicos_map)

@clinica_vida.route('/agendar', methods=['POST'])
def agendar():
    global next_agendamento_id
    try:
        paciente_id = int(request.form['paciente_id'])
        medico_id = int(request.form['medico_id'])
        data = request.form['data']
        hora = request.form['hora']
        especialidade = request.form['especialidade'].strip()

        # Validação simples
        if paciente_id and medico_id and data and hora and especialidade:
            novo_agendamento = {
                "id": next_agendamento_id,
                "paciente_id": paciente_id,
                "medico_id": medico_id,
                "data": data,
                "hora": hora,
                "especialidade": especialidade
            }
            agendamentos.append(novo_agendamento)
            next_agendamento_id += 1

    except (ValueError, KeyError):
        pass # Ignora erros de formulário

    return redirect(url_for('listar_agendamentos'))

# --- ROTAS DE MÉDICOS ---
@clinica_vida.route('/api/horarios_disponiveis/<int:medico_id>/<string:data>')
def api_horarios_disponiveis(medico_id, data):
    """Retorna uma lista de horários disponíveis para um médico em uma data específica."""
    
    # 1. Define os horários de trabalho padrão (ex: 8h às 17h, com intervalo de 30 min)
    horarios_trabalho = []
    hora_inicio = datetime.strptime("08:00", "%H:%M")
    hora_fim = datetime.strptime("17:00", "%H:%M")
    intervalo = timedelta(minutes=30)

    hora_atual = hora_inicio
    while hora_atual < hora_fim:
        horarios_trabalho.append(hora_atual.strftime("%H:%M"))
        hora_atual += intervalo

    # 2. Coleta os horários já agendados para o médico na data
    horarios_agendados = set()
    for ag in agendamentos:
        if ag['medico_id'] == medico_id and ag['data'] == data:
            horarios_agendados.add(ag['hora'])
    
    # 3. Filtra os horários de trabalho, removendo os que já estão agendados
    horarios_disponiveis = [h for h in horarios_trabalho if h not in horarios_agendados]

    return jsonify(horarios_disponiveis)

@clinica_vida.route('/medicos')
def listar_medicos():
    return render_template('medicos.html', medicos=medicos)

@clinica_vida.route('/medicos/cadastrar', methods=['POST'])
def cadastrar_medico():
    global next_medico_id
    try:
        nome = request.form['nome'].strip()
        especialidade = request.form['especialidade'].strip()
        crm = request.form['crm'].strip()

        if nome and especialidade and crm:
            novo_medico = {
                "id": next_medico_id,
                "nome": nome,
                "especialidade": especialidade,
                "crm": crm
            }
            medicos.append(novo_medico)
            next_medico_id += 1
    except (ValueError, KeyError):
        pass # Ignora erros
    
    return redirect(url_for('listar_medicos'))

# --- ROTAS DE EXAMES ---
@clinica_vida.route('/exames')
def listar_exames():
    # Cria mapas para facilitar a exibição dos nomes no template
    pacientes_map = {p["id"]: p["nome"] for p in pacientes}
    medicos_map = {m["id"]: m["nome"] for m in medicos}
    return render_template('exames.html', 
                           exames=exames, 
                           pacientes=pacientes, 
                           medicos=medicos,
                           pacientes_map=pacientes_map,
                           medicos_map=medicos_map)

@clinica_vida.route('/exames/solicitar', methods=['POST'])
def solicitar_exame():
    global next_exame_id
    try:
        paciente_id = int(request.form['paciente_id'])
        medico_id = int(request.form['medico_id'])
        tipo_exame = request.form['tipo_exame'].strip()

        if paciente_id and medico_id and tipo_exame:
            novo_exame = {
                "id": next_exame_id,
                "paciente_id": paciente_id,
                "medico_id": medico_id,
                "tipo_exame": tipo_exame,
                "data_solicitacao": get_data_atual(),
                "status": "Solicitado"
            }
            exames.append(novo_exame)
            next_exame_id += 1
    except (ValueError, KeyError):
        pass # Ignora erros
    return redirect(url_for('listar_exames'))

# --- ROTAS DE RELATÓRIOS ---
@clinica_vida.route('/relatorios', methods=['GET', 'POST'])
def relatorios():
    if request.method == 'POST':
        mes_ano_selecionado = request.form.get('mes_relatorio')
    else:
        # Define o mês atual como padrão na primeira visita
        mes_ano_selecionado = datetime.now().strftime('%Y-%m')

    # Filtra os dados com base no mês/ano selecionado (formato 'YYYY-MM')
    total_novos_pacientes = len([p for p in pacientes if p.get('data_cadastro', '').startswith(mes_ano_selecionado)])
    total_atendimentos = len([a for a in atendimentos if a['data_atendimento'].startswith(mes_ano_selecionado)])
    total_agendamentos = len([ag for ag in agendamentos if ag['data'].startswith(mes_ano_selecionado)])
    total_exames = len([ex for ex in exames if ex['data_solicitacao'].startswith(mes_ano_selecionado)])

    # Converte 'YYYY-MM' para um formato mais legível para exibição, ex: "Maio de 2024"
    try:
        data_obj = datetime.strptime(mes_ano_selecionado, '%Y-%m')
        # Forçar o locale para português para garantir o nome do mês correto
        import locale
        locale.setlocale(locale.LC_TIME, 'pt_BR.UTF-8')
        mes_legivel = data_obj.strftime('%B de %Y').capitalize()
    except (ValueError, locale.Error):
        mes_legivel = "Mês inválido"

    return render_template('relatorios.html', 
                           mes_selecionado=mes_ano_selecionado,
                           mes_legivel=mes_legivel,
                           total_novos_pacientes=total_novos_pacientes,
                           total_atendimentos=total_atendimentos,
                           total_agendamentos=total_agendamentos,
                           total_exames=total_exames)

# Garante que o servidor só rode quando o script for executado diretamente
if __name__ == '__main__':
    # O debug=True faz o servidor reiniciar automaticamente quando você salva o arquivo
    clinica_vida.run(debug=True)

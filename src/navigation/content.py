"""Conteudo demonstrativo local do A.R.C. NAV.

Pode ser editado sem alterar classificacao, rastreamento ou comandos.
Nao representa uma apresentacao real importada de PowerPoint.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Pagina:
    secao: str
    titulo: str
    resumo: str
    topicos: tuple[str, ...]
    nota: str


PAGINAS = (
    Pagina(
        'APRESENTAÇÃO', 'Navegação sem contato',
        'Uma interface experimental que permite navegar por conteúdos digitais usando uma webcam convencional.',
        ('Reconhecimento de uma mão', 'Sete configurações manuais', 'Comandos executados no visualizador local'),
        'Abra com a finalidade da aplicação: explorar outra modalidade de interação, não substituir todos os periféricos.'),
    Pagina(
        'CONTEXTO', 'O problema de interação',
        'Durante uma exposição, operar teclado e mouse pode interromper a atenção dedicada ao conteúdo.',
        ('Avançar sem se aproximar do computador', 'Reduzir interrupções na apresentação', 'Manter controle visual sobre a ação executada'),
        'O problema é delimitado ao cenário de apresentação. Ainda não há estudo com público externo.'),
    Pagina(
        'BASE TÉCNICA', 'Da imagem aos landmarks',
        'O protótipo processa os frames localmente e utiliza o Hand Landmarker para localizar 21 pontos da mão.',
        ('OpenCV: captura de vídeo', 'MediaPipe: detecção e rastreamento', 'NumPy e funções geométricas: medidas relativas'),
        'As distâncias são relativas à palma e não devem ser interpretadas em centímetros.'),
    Pagina(
        'RECONHECIMENTO', 'Do gesto à intenção',
        'Cada pose é interpretada por regras geométricas e confirmada após um período mínimo de estabilidade.',
        ('Candidato reconhecido', 'Confirmação temporal', 'Evento único com proteção contra repetição'),
        'A estabilidade reduz oscilações, mas não elimina todas as classificações indevidas.'),
    Pagina(
        'INTERAÇÃO', 'Sete gestos, sete funções',
        'As configurações foram escolhidas para ações distintas no visualizador, sem duplicar a navegação.',
        ('Aberta / fechada: ativar ou bloquear', 'Indicador / V: próximo ou anterior', 'Três dedos: foco • pinça: ampliação • polegar: notas'),
        'As funções foram definidas no Desafio 11 e permanecem sujeitas a ajustes após a avaliação.'),
    Pagina(
        'USABILIDADE', 'Feedback e prevenção de erros',
        'O sistema informa o gesto estável, o estado da interação e a última ação aplicada ao conteúdo.',
        ('Feedback contínuo no painel', 'Somente um comando por pose sustentada', 'Comandos bloqueados não modificam a apresentação'),
        'Observe erros como gestos de transição, perda de mão e repetição involuntária.'),
    Pagina(
        'AVALIAÇÃO', 'Como medir o funcionamento',
        'A validação exige tarefas reproduzíveis, registro de acertos e descrição das condições de execução.',
        ('Verificar a ação correspondente a cada gesto', 'Registrar falhas e comandos involuntários', 'Repetir em diferentes posições e condições'),
        'A implementação do D13 não comprova taxa de acerto. Os testes quantitativos pertencem ao D14.'),
    Pagina(
        'CONCLUSÃO', 'Protótipo demonstrável',
        'O A.R.C. NAV associa o reconhecimento experimental a operações concretas de navegação digital.',
        ('Integração dos módulos de visão e interação', 'Execução local, sem serviços externos', 'Documentação e testes complementares previstos'),
        'Encerre mostrando que o próximo passo é medir estabilidade e corrigir os casos de erro observados.'),
)

    '''
        {
            id: 'roteiro_a',
            titulo: 'Roteiro de Inspeção de Alimentos',
            descricao:
            'Roteiro de Inspeção em Estabelecimentos Comerciais de Alimentos e Serviços de Alimentação',
            status: 'Disponível',
        },

        
        {
            id: 'roteiro_b',
            titulo: 'Roteiro B',
            descricao:
            'Roteiro de Inspeção em Estabelecimentos Comerciais',
            status: 'Disponível',
        },

        
        
        {
            id: 'formulario_c',
            titulo: 'Formulário C',
            descricao:
            'Roteiro de Inspeção de Serviços',
            status: 'Disponível',
        },
    '''
    
    ''' adicionando os dados iniciais que devem existir assim que criar o banco de dados'''
    formularios_table = sa.table(
        "formularios",
        sa.column("id", sa.UUID()),
        sa.column("titulo", sa.String()),
        sa.column("descricao", sa.String()),
        sa.column("status", sa.String()),
    )

    op.bulk_insert(
        formularios_table,
        [{'titulo': "Roteiro de Inspeção de Alimentos", 
          'descricao': "Roteiro de Inspeção em Estabelecimentos Comerciais de Alimentos e Serviços de Alimentação", 
          'status': "Disponível"},

         {'titulo': "Roteiro B", 
          'descricao': "Roteiro de Inspeção em Estabelecimentos Comerciais", 
          'status': "Disponível"},

         {'titulo': "Roteiro B", 
          'descricao': "Roteiro de Inspeção de Serviços", 
          'status': "Disponível"}
          ],
    )







    ''' adicionando os dados iniciais que devem existir assim que criar o banco de dados'''

   
    organizacoes_table = sa.table(
        'organizacoes',
        sa.column('nome', sa.String()),
        sa.column('setor', sa.String()),
    )


    cidades = ['Mogi das Cruzes', 'Salesópolis', 'Caraguatatuba']
    setores = [
        'Vigilância Sanitária',
        'Vigilância Zoonose',
        'Vigilância Epidemiológica',
    ]
    op.bulk_insert(
        organizacoes_table,
        [{'nome': cidade, 'setor': setor} for cidade in cidades for setor in setores],
    )








    ''' adicionando os dados iniciais que devem existir assim que criar o banco de dados'''

    '''
  { ordem: 1, secao: 'Identificação do estabelecimento' },
  { ordem: 2, secao: 'Documentação de Apresentação Obrigatória' },
  { ordem: 3, secao: 'Responsabilidade técnica' },
  { ordem: 4, secao: 'Funcionários' },
  { ordem: 5, secao: 'Recebimento de Insumos' },
  { ordem: 6, secao: 'Armazenamento e Estocagem' },
  { ordem: 7, secao: 'Refrigerador, Freezer e Câmaras Frias'},
  { ordem: 8, secao: 'Preparo de Alimentos' },
  { ordem: 9, secao: 'Exposição para Venda e Consumo' },
  { ordem: 10, secao: 'Higienização das Instalação e Ambiente' },
  { ordem: 11, secao: 'Edificações e Instalações' },
  { ordem: 12, secao: 'Vestiários e Instalações Sanitárias \n dos Funcionários' },
  { ordem: 13, secao: 'Outras Observações' },
    '''

    
    from sqlalchemy import select

    formulario_id_form1 = op.get_bind().execute(
        select(formularios_table.c.id).where(
            formularios_table.c.titulo == "Roteiro de Inspeção de Alimentos"
        )
    ).scalar_one()

    secoes_table = sa.table(
        "formulario_secoes",
        sa.column("id", sa.UUID()),
        sa.column("formulario_id", sa.UUID()),
        sa.column("ordem", sa.Integer()),
        sa.column("secao", sa.String()),
    )


    secoes = [
                { 'ordem': 1, 'secao': 'Identificação do estabelecimento' },
                { 'ordem': 2, 'secao': 'Documentação de Apresentação Obrigatória' },
                { 'ordem': 3, 'secao': 'Responsabilidade técnica' },
                { 'ordem': 4, 'secao': 'Funcionários' },
                { 'ordem': 5, 'secao': 'Recebimento de Insumos' },
                { 'ordem': 6, 'secao': 'Armazenamento e Estocagem' },
                { 'ordem': 7, 'secao': 'Refrigerador, Freezer e Câmaras Frias'},
                { 'ordem': 8, 'secao': 'Preparo de Alimentos' },
                { 'ordem': 9, 'secao': 'Exposição para Venda e Consumo' },
                { 'ordem': 10, 'secao': 'Higienização das Instalação e Ambiente' },
                { 'ordem': 11, 'secao': 'Edificações e Instalações' },
                { 'ordem': 12, 'secao': 'Vestiários e Instalações Sanitárias \n dos Funcionários' },
                { 'ordem': 13, 'secao': 'Outras Observações' }
    ]

    op.bulk_insert(
    secoes_table,
    [{"formulario_id": formulario_id_form1, **secao} for secao in secoes],
    )



    
    from sqlalchemy import select


    '''
    formulario_id_form1 é o id do roteiro de inspeção de estabelecimentos de 
    alimentação
    '''

    secao_campos_ids = op.get_bind().execute(
        select(secoes_table.c.id)
        .where(secoes_table.c.formulario_id==formulario_id_form1)
        .order_by(secoes_table.c.ordem)
    ).scalars().all()

    campos_table = sa.table(
        "formulario_campos",
        sa.column("secao_id", sa.UUID()),
        sa.column("pergunta", sa.String(length=500)),
        sa.column("tipo", sa.String(length=100)),
        sa.column("ordem", sa.Integer()),
    )




    secoes = [
            {"secao_id": secao_campos_ids[0], "pergunta": "Data", "tipo":"texto", "ordem":1},
            {"secao_id": secao_campos_ids[0], "pergunta": "Nome do Estabelecimento", "tipo":"texto" ,"ordem":2},
            {"secao_id": secao_campos_ids[0], "pergunta": "CNPJ","tipo": "texto",  "ordem":3},
            {"secao_id": secao_campos_ids[0], "pergunta": "Endereço","tipo":"texto", "ordem":4},

            {"secao_id": secao_campos_ids[1], "pergunta": "Manual de boas práticas e POPs", "tipo":"alternativa", "ordem":1},
            {"secao_id": secao_campos_ids[1], "pergunta": "PCMSO (Programa de Controle Médico de Saúde Ocupacional)", "tipo":"alternativa", "ordem":2},
            {"secao_id": secao_campos_ids[1], "pergunta": "LTCAT (Laudo Técnico de Condições Ambientais do Trabalho)", "tipo":"alternativa", "ordem":3},
            {"secao_id": secao_campos_ids[1], "pergunta": "PGR (Programa de Gerenciamento de Riscos)", "tipo":"alternativa", "ordem":4},
            {"secao_id": secao_campos_ids[1], "pergunta": "PGRS (Programa de Gerenciamento de Resíduos Sólidos)", "tipo":"alternativa", "ordem":5},
            {"secao_id": secao_campos_ids[1], "pergunta": "Limpeza de caixa de água", "tipo":"alternativa", "ordem":6},
            {"secao_id": secao_campos_ids[1], "pergunta": "Curso de manipulação de alimentos", "tipo":"alternativa", "ordem":7},

            {"secao_id": secao_campos_ids[2], "pergunta": "Responsável técnico ciente", "tipo":"avaliacao", "ordem":1},

            {"secao_id": secao_campos_ids[3], "pergunta": "ASO: exames anuais de coprocultura e parasitológico", "tipo":"avaliacao", "ordem":1},
            {"secao_id": secao_campos_ids[3], "pergunta": "Higiene, lesões, infecções, uso de adornos e hábitos irregulares", "tipo":"avaliacao", "ordem":2},
            {"secao_id": secao_campos_ids[3], "pergunta": "Uso de EPI e uniforme", "tipo":"avaliacao", "ordem":3},

            {"secao_id": secao_campos_ids[4], "pergunta": "Condição dos insumos e local de recebimento de mercadorias", "tipo":"avaliacao", "ordem":1},
            {"secao_id": secao_campos_ids[4], "pergunta": "Registro de temperatura para produtos de controle térmico", "tipo":"avaliacao", "ordem":2},
            {"secao_id": secao_campos_ids[4], "pergunta": "Produto reprovado armazenado em área correta", "tipo":"avaliacao", "ordem":3},

            {"secao_id": secao_campos_ids[5], "pergunta": "Dimensionamento compatível", "tipo":"avaliacao", "ordem":1},
            {"secao_id": secao_campos_ids[5], "pergunta": "Local livre de material inservível", "tipo":"avaliacao", "ordem":2},
            {"secao_id": secao_campos_ids[5], "pergunta": "Área livre de material de limpeza", "tipo":"avaliacao", "ordem":3},
            {"secao_id": secao_campos_ids[5], "pergunta": "Protegido contra material contaminante", "tipo":"avaliacao", "ordem":4},
            {"secao_id": secao_campos_ids[5], "pergunta": "Sem contato direto com o chão, em paletes corretos", "tipo":"avaliacao", "ordem":5},
            {"secao_id": secao_campos_ids[5], "pergunta": "Produtos impróprios para consumo segregados corretamente?", "tipo":"avaliacao", "ordem":6},
            {"secao_id": secao_campos_ids[5], "pergunta": "O armazenamento de matérias-primas está em local adequado e identificado, contendo marca, data de fracionamento, designação e prazo de validade", "tipo":"avaliacao", "ordem":7},

            {"secao_id": secao_campos_ids[6], "pergunta": "Refrigerador em boas condições de uso", "tipo":"avaliacao", "ordem":1},
            {"secao_id": secao_campos_ids[6], "pergunta": "Armazenamento dentro do refrigerador", "tipo":"avaliacao", "ordem":2},
            {"secao_id": secao_campos_ids[6], "pergunta": "Alimentos que não observarem os parâmetros sanitários devem ser descartados", "tipo":"avaliacao", "ordem":3},
            {"secao_id": secao_campos_ids[6], "pergunta": "Registro de temperatura dos refrigerados", "tipo":"avaliacao", "ordem":4},
            {"secao_id": secao_campos_ids[6], "pergunta": "Câmara frigorífica com termômetro em área externa", "tipo":"avaliacao", "ordem":5},
            {"secao_id": secao_campos_ids[6], "pergunta": "Dispositivo de segurança em área interna", "tipo":"avaliacao", "ordem":6},
            {"secao_id": secao_campos_ids[6], "pergunta": "Isenta de ralo ou grelha", "tipo":"avaliacao", "ordem":7},

            {"secao_id": secao_campos_ids[7], "pergunta": "Risco de contaminação cruzada entre alimentos prontos/crus/embalagens inadequadas", "tipo":"avaliacao", "ordem":1},
            {"secao_id": secao_campos_ids[7], "pergunta": "Preparo de alimentos em área externa", "tipo":"alternativa", "ordem":2},
            {"secao_id": secao_campos_ids[7], "pergunta": "Descongelamento segue a norma ou recomendação do fabricante", "tipo":"avaliacao", "ordem":3},
            {"secao_id": secao_campos_ids[7], "pergunta": "Dessalga segue a norma ou recomendação do fabricante", "tipo":"avaliacao", "ordem":4},
            {"secao_id": secao_campos_ids[7], "pergunta": "Manipulação de produtos de origem animal em área correta e climatizada", "tipo":"avaliacao", "ordem":5},
            {"secao_id": secao_campos_ids[7], "pergunta": "Higienização de hortifrutigranjeiros: lavagem", "tipo":"avaliacao", "ordem":6},
            {"secao_id": secao_campos_ids[7], "pergunta": "Desinfecção com saneantes aprovados", "tipo":"avaliacao", "ordem":7},
            {"secao_id": secao_campos_ids[7], "pergunta": "Enxágue e lavagem", "tipo":"alternativa", "ordem":8},
            {"secao_id": secao_campos_ids[7], "pergunta": "POP sobre higienização de hortifrutigranjeiros", "tipo":"avaliacao", "ordem":9},
            {"secao_id": secao_campos_ids[7], "pergunta": "Ovos devem possuir selo de inspeção", "tipo":"avaliacao", "ordem":10},
            {"secao_id": secao_campos_ids[7], "pergunta": "Uso de ovos pasteurizados, desidratados ou cozidos em preparações que não sofrerão cocção", "tipo":"avaliacao", "ordem":11},
            {"secao_id": secao_campos_ids[7], "pergunta": "Aviso sobre alimentos crus ou mal cozidos", "tipo":"avaliacao", "ordem":12},
            {"secao_id": secao_campos_ids[7], "pergunta": "Resfriamento e reaquecimento dos alimentos conforme a legislação", "tipo":"avaliacao", "ordem":13},

            {"secao_id": secao_campos_ids[8], "pergunta": "Balcões: contaminação cruzada com dispositivo de fechamento", "tipo":"avaliacao", "ordem":1},
            {"secao_id": secao_campos_ids[8], "pergunta": "Utensílios para autosserviço devem ser longos para garantir o distanciamento entre a mão do usuário e os alimentos", "tipo":"avaliacao", "ordem":2},
            {"secao_id": secao_campos_ids[8], "pergunta": "Registro de temperatura de alimentos expostos à venda", "tipo":"avaliacao", "ordem":3},
            {"secao_id": secao_campos_ids[8], "pergunta": "Molhos e condimentos oferecidos em embalagem de uso único", "tipo":"avaliacao", "ordem":4},
            {"secao_id": secao_campos_ids[8], "pergunta": "Pagamento em área separada, sem manipulação de alimentos", "tipo":"avaliacao", "ordem":5},
            {"secao_id": secao_campos_ids[8], "pergunta": "Guarda de amostras do serviço de alimentação por 96 horas", "tipo":"avaliacao", "ordem":6},

            {"secao_id": secao_campos_ids[9], "pergunta": "Higienização e boas condições do ambiente", "tipo":"avaliacao", "ordem":1},
            {"secao_id": secao_campos_ids[9], "pergunta": "Higienização e boas condições dos equipamentos (se possível, os equipamentos devem ser desmontados uma vez ao dia)", "tipo":"avaliacao", "ordem":2},
            {"secao_id": secao_campos_ids[9], "pergunta": "Processo de limpeza (lavagem a seco, panos etc.)", "tipo":"avaliacao", "ordem":3},
            {"secao_id": secao_campos_ids[9], "pergunta": "Condição dos equipamentos e utensílios usados na limpeza (esponja, vassoura etc.)", "tipo":"avaliacao", "ordem":4},
            {"secao_id": secao_campos_ids[9], "pergunta": "Escoar água em via pública", "tipo":"avaliacao", "ordem":5},
            {"secao_id": secao_campos_ids[9], "pergunta": "Manter ou permitir a entrada de animais", "tipo":"avaliacao", "ordem":6},

            {"secao_id": secao_campos_ids[10], "pergunta": "Áreas internas e externas livres de insalubridade", "tipo":"avaliacao", "ordem":1},
            {"secao_id": secao_campos_ids[10], "pergunta": "Existência de lavatórios em número suficiente", "tipo":"avaliacao", "ordem":2},
            {"secao_id": secao_campos_ids[10], "pergunta": "Na área de consumação deve existir lavatório", "tipo":"avaliacao", "ordem":3},
            {"secao_id": secao_campos_ids[10], "pergunta": "Armazenamento de utensílios em ambiente livre de contaminante", "tipo":"avaliacao", "ordem":4},
            {"secao_id": secao_campos_ids[10], "pergunta": "Piso em boas condições de uso", "tipo":"avaliacao", "ordem":5},
            {"secao_id": secao_campos_ids[10], "pergunta": "Boa drenagem de água com ralos escamoteáveis", "tipo":"avaliacao", "ordem":6},
            {"secao_id": secao_campos_ids[10], "pergunta": "Paredes e tetos em boas condições, revestidos de materiais lisos e de fácil limpeza, livres de bolor, sujidade e irregularidades", "tipo":"avaliacao", "ordem":7},
            {"secao_id": secao_campos_ids[10], "pergunta": "Janelas e aberturas devem possuir telas milimétricas", "tipo":"avaliacao", "ordem":8},
            {"secao_id": secao_campos_ids[10], "pergunta": "Lâmpadas com proteção antiexplosão", "tipo":"avaliacao", "ordem":9},
            {"secao_id": secao_campos_ids[10], "pergunta": "Conforto térmico e boa circulação/qualidade do ar", "tipo":"avaliacao", "ordem":10},

            {"secao_id": secao_campos_ids[11], "pergunta": "Bom estado de conservação", "tipo":"avaliacao", "ordem":1},
            {"secao_id": secao_campos_ids[11], "pergunta": "Guarda de pertences", "tipo":"avaliacao", "ordem":2},

            {"secao_id": secao_campos_ids[12], "pergunta": "Outras observações", "tipo":"texto", "ordem":1},

    ]

    op.bulk_insert(
        campos_table,
        secoes,
    )
   
   
   
   




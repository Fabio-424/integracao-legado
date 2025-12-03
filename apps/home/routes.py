# -*- encoding: utf-8 -*-
"""
Copyright (c) 2019 - present AppSeed.us
"""

from apps.home import blueprint
from flask import render_template, request
from flask_login import login_required
from jinja2 import TemplateNotFound
import sqlite3
import os


@blueprint.route('/index')
def index():
    # === INTEGRAÇÃO COM BLUESEER - DADOS REAIS ===
    try:
        # Conectar ao banco do BlueSeer
        db_path = 'legacy_db/bsdb.db'
        if os.path.exists(db_path):
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Buscar estatísticas REAIS do BlueSeer
            cursor.execute('SELECT COUNT(*) FROM item_mstr WHERE it_status = "ACTIVE"')
            total_produtos = cursor.fetchone()[0]
            
            cursor.execute('SELECT AVG(it_sell_price) FROM item_mstr WHERE it_status = "ACTIVE"')
            preco_medio = cursor.fetchone()[0] or 0
            
            cursor.execute('SELECT COUNT(DISTINCT it_prodline) FROM item_mstr WHERE it_status = "ACTIVE"')
            total_categorias = cursor.fetchone()[0]
            
            cursor.execute('SELECT SUM(it_sell_price) FROM item_mstr WHERE it_status = "ACTIVE"')
            valor_total = cursor.fetchone()[0] or 0
            
            # Buscar alguns produtos para mostrar
            cursor.execute('''
                SELECT it_item, it_desc, it_sell_price 
                FROM item_mstr 
                WHERE it_status = "ACTIVE" 
                LIMIT 5
            ''')
            produtos_recentes = cursor.fetchall()
            
            conn.close()
            
            print(f"✅ Dados reais carregados: {total_produtos} produtos")
            
            return render_template('home/index.html', 
                                 segment='index',
                                 # Dados REAIS do BlueSeer
                                 total_produtos=total_produtos,
                                 preco_medio=preco_medio,
                                 total_categorias=total_categorias,
                                 valor_total=valor_total,
                                 produtos_recentes=produtos_recentes)
        else:
            print("❌ Banco do BlueSeer não encontrado")
            return render_template('home/index.html', segment='index')
            
    except Exception as e:
        print(f"❌ Erro na integração: {e}")
        # Fallback para dados fictícios
        return render_template('home/index.html', segment='index')


@blueprint.route('/<template>')
@login_required
def route_template(template):

    try:

        if not template.endswith('.html'):
            template += '.html'

        # Detect the current page
        segment = get_segment(request)

        # Serve the file (if exists) from app/templates/home/FILE.html
        return render_template("home/" + template, segment=segment)

    except TemplateNotFound:
        return render_template('home/page-404.html'), 404

    except:
        return render_template('home/page-500.html'), 500


# Helper - Extract current page name from request
def get_segment(request):

    try:

        segment = request.path.split('/')[-1]

        if segment == '':
            segment = 'index'

        return segment

    except:
        return None
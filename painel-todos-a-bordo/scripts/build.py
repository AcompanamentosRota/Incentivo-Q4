#!/usr/bin/env python3
"""Monta o painel Todos a Bordo 3.0 em um único HTML: junta template, imagens, motor, adaptador e base de segmentação.

Grava em frontend/todos-a-bordo.html, publicado no GitHub Pages junto com a API (./api/v1/).
Determinístico: sem mudança na fonte, o HTML sai idêntico ao commitado.

Embute (base64, nada de site externo):
  - src/assets/fundo.jpg                       -> fundo azul com o trem (regras, seção 10)
  - src/assets/logo-todos-a-bordo.png          -> logo ao centro, sem brilho
  - src/assets/logo-coca-cola-bandeirantes.png -> à esquerda, menor
  - src/assets/logo-im.png                     -> à esquerda
  As quatro são as versões já reduzidas que vieram embutidas no mockup v5 aprovado em 16/12/2026.
  - data/segmentacao.json como BASE_SEGMENTACAO_TAB e data/historico_sac.json como HISTORICO_SAC_TAB, lidos pelo
    adaptador.
"""
import base64, pathlib

raiz = pathlib.Path(__file__).resolve().parent.parent
src = raiz / 'src'
ler = lambda p: p.read_text(encoding='utf-8')
t = ler(src / 'app.tpl.html')


def uri(nome, tipo):
    return 'data:%s;base64,%s' % (tipo, base64.b64encode((src / 'assets' / nome).read_bytes()).decode('ascii'))


fundo = 'background:#001f55 url(%s) center/100%% 100%% no-repeat' % uri('fundo.jpg', 'image/jpeg')

for marca, conteudo in (('/*__FUNDO__*/', fundo),
                        ('/*__IMG_COCA__*/', uri('logo-coca-cola-bandeirantes.png', 'image/png')),
                        ('/*__IMG_IM__*/', uri('logo-im.png', 'image/png')),
                        ('/*__IMG_LOGO__*/', uri('logo-todos-a-bordo.png', 'image/png')),
                        ('/*__MOTOR__*/', ler(src / 'motor.js')),
                        ('/*__ADAPTER__*/', ler(src / 'adapter.js')),
                        ('/*__BASE__*/', ler(raiz / 'data' / 'segmentacao.json').rstrip('\n')),
                        ('/*__HIST__*/', ler(raiz / 'data' / 'historico_sac.json').rstrip('\n'))):
    assert t.count(marca) == 1, f'marca {marca} ausente ou repetida no template'
    t = t.replace(marca, conteudo)

saida = raiz.parent / 'frontend' / 'todos-a-bordo.html'
saida.write_text(t, encoding='utf-8', newline='\n')
print('Gerado:', saida, f'({len(t)//1024} KB)')

from flask import Flask, render_template, request, redirect, url_for, session, send_from_directory, jsonify
import sqlite3
import json
import subprocess
import re
from datetime import datetime, timedelta
import functools
import os
from dotenv import load_dotenv
import mercadopago

load_dotenv()
MP_ACCESS_TOKEN = os.getenv('MERCADOPAGO_ACCESS_TOKEN')
mp_sdk = mercadopago.SDK(MP_ACCESS_TOKEN)

app = Flask(__name__)

def get_fecha_operativa():
    ahora = datetime.now()
    if ahora.hour < 11:
        ayer = ahora - timedelta(days=1)
        return ayer.strftime('%Y-%m-%d %H:%M:%S')
    return ahora.strftime('%Y-%m-%d %H:%M:%S')

app.secret_key = 'mdk_secret_key_2026'
CONTRASENA = 'MDK2026'
COMISION_PEDIDOSYA = 0.25

def get_db():
    conn = sqlite3.connect('mdk.db', timeout=30)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute('PRAGMA journal_mode=WAL')
        conn.execute('PRAGMA busy_timeout=30000')
    except:
        pass
    return conn

def login_requerido(f):
    @functools.wraps(f)
    def decorador(*args, **kwargs):
        if session.get('rol') != 'dueno':
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorador

def login_requerido_empleado(f):
    @functools.wraps(f)
    def decorador(*args, **kwargs):
        if session.get('rol') not in ['dueno', 'empleado']:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorador

def limpiar_respuesta(texto):
    texto = re.sub(r'\x1b\[[0-9;]*[KkDdCc]', '', texto)
    texto = re.sub(r'[^\x20-\x7EáéíóúÁÉÍÓÚñÑ¿¡]', '', texto)
    texto = re.sub(r'\b(\w+?)\1\b', r'\1', texto)
    texto = re.sub(r'\b(\w{3,}?)\1\b', r'\1', texto)
    texto = texto.strip()
    return texto

def preguntar_deepseek(pregunta):
    try:
        import urllib.request
        
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {os.getenv('GROQ_API_KEY')}",
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/json",
            "Accept-Language": "es-ES,es;q=0.9,en;q=0.8"
        }
        data = {
            "model": "openai/gpt-oss-20b",
            "messages": [{"role": "user", "content": pregunta}],
            "temperature": 0.7
        }
        req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers=headers)
        
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode('utf-8'))
            respuesta = result['choices'][0]['message']['content']
            return limpiar_respuesta(respuesta)[:800]
    except Exception as e:
        return f"Error de conexion con la IA: {str(e)}"

def get_emoji(nombre):
    nombre_lower = nombre.lower()
    if 'bolsa de panes' in nombre_lower: return '🥖'
    if 'pan individual' in nombre_lower: return '🫓'
    emojis = {'shawarma': '🌯','falafel': '🧆','fatay': '🥟','humus': '🫘','kebbe': '🥩','papas': '🍟','helado': '🍨','deditos': '🍡','baklava': '🍯','coca': '🥤','smudis': '🥤','agua': '💧','cerveza': '🍺','baileys': '🥃','gin': '🍸','vino': '🍷','pan': '🫓'}
    for clave, emoji in emojis.items():
        if clave in nombre_lower: return emoji
    return '🍽️'

def orden_importancia(nombre):
    nombre_lower = nombre.lower()
    if 'combo' in nombre_lower: return 5
    elif 'shawarma' in nombre_lower: return 0
    elif 'falafel' in nombre_lower: return 1
    elif 'fatay' in nombre_lower: return 2
    elif 'humus' in nombre_lower: return 3
    elif 'kebbe' in nombre_lower: return 4
    elif 'papas' in nombre_lower: return 6
    elif any(p in nombre_lower for p in ['postre', 'helado', 'deditos', 'baklava']): return 7
    elif any(b in nombre_lower for b in ['agua', 'coca', 'smudis', 'cerveza', 'baileys', 'gin', 'vino']): return 8
    else: return 9

def es_empleado():
    return session.get('rol') != 'dueno'

from init_db import inicializar_base_datos
inicializar_base_datos()

@app.before_request
def verificar_cierre_obligatorio():
    rutas_empleado = ['/empleado', '/ventas', '/productos', '/stock', '/gastos']
    if request.path in rutas_empleado and session.get('rol') == 'empleado':
        ahora = datetime.now()
        if (ahora.hour * 60 + ahora.minute) >= (99 * 60 + 30):
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM cierres_caja WHERE fecha = date('now')")
            ya_cerro = cursor.fetchone()[0] > 0
            conn.close()
            if not ya_cerro:
                return redirect(url_for('cierre_caja'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        contrasena = request.form.get('contrasena', '')
        if contrasena == CONTRASENA:
            session['autenticado'] = True
            session['rol'] = 'dueno'
            return redirect(url_for('inicio'))
        else:
            return render_template('login.html', error="Contraseña incorrecta")
    return render_template('login.html', error=None)

@app.route('/cierre_caja', methods=['GET', 'POST'])
@login_requerido_empleado
def cierre_caja():
    conn = get_db()
    cursor = conn.cursor()
    es_dueno = (session.get('rol') == 'dueno')
    cursor.execute("SELECT * FROM cierres_caja WHERE fecha = date('now')")
    cierre_existente = cursor.fetchone()
    cursor.execute("SELECT COALESCE(SUM(total), 0) FROM ventas WHERE date(fecha) = date('now') AND metodo_pago = 'efectivo'")
    efectivo_esperado = cursor.fetchone()[0]
    cursor.execute("SELECT COALESCE(SUM(total), 0) FROM ventas WHERE date(fecha) = date('now') AND metodo_pago = 'mercadopago'")
    mercadopago_esperado = cursor.fetchone()[0]
    
    if request.method == 'POST' and not cierre_existente:
        try:
            efectivo_contado = float(request.form.get('efectivo_contado', 0) or 0)
            # Si no se ingresa MercadoPago, asumimos que se cobró todo (entra directo a la cuenta)
            mercadopago_contado = mercadopago_esperado
            observaciones = request.form.get('observaciones', '')
            total_esperado = efectivo_esperado + mercadopago_esperado
            total_contado = efectivo_contado + mercadopago_contado
            cursor.execute('''INSERT INTO cierres_caja (fecha, efectivo_esperado, efectivo_contado, mercadopago_esperado, mercadopago_contado, diferencia_efectivo, diferencia_mercadopago, total_esperado, total_contado, diferencia_total, observaciones) VALUES (date('now'), ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', (efectivo_esperado, efectivo_contado, mercadopago_esperado, mercadopago_contado, efectivo_contado - efectivo_esperado, mercadopago_contado - mercadopago_esperado, total_esperado, total_contado, total_contado - total_esperado, observaciones))
            conn.commit()
            cursor.execute("SELECT * FROM cierres_caja WHERE fecha = date('now')")
            cierre_existente = cursor.fetchone()
        except: pass
        
    historial = []
    if es_dueno:
        cursor.execute("SELECT * FROM cierres_caja ORDER BY fecha DESC LIMIT 30")
        historial = cursor.fetchall()
    conn.close()
    return render_template('cierre_caja.html', cierre_existente=cierre_existente, efectivo_esperado=efectivo_esperado, mercadopago_esperado=mercadopago_esperado, historial=historial, es_dueno=es_dueno, empleado=es_empleado())

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/empleado')
def empleado():
    if session.get('rol') != 'dueno':
        session['rol'] = 'empleado'
    return render_template('empleado.html')

@app.route('/')
def inicio():
    if not session.get('autenticado'):
        return redirect(url_for('pedido_cliente'))
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT COALESCE(SUM(total), 0) FROM ventas WHERE date(fecha) = date('now')")
    ventas_hoy = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM ventas WHERE date(fecha) = date('now')")
    pedidos_hoy = cursor.fetchone()[0]
    cursor.execute("SELECT SUM(monto_mensual) / 16 FROM gastos_fijos")
    gasto_diario = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM productos WHERE stock <= stock_minimo")
    stock_bajo = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM productos")
    total_productos = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM clientes")
    total_clientes = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM ingredientes WHERE stock_actual <= stock_minimo")
    ingredientes_bajos = cursor.fetchone()[0]
    conn.close()
    return render_template('inicio.html', ventas_hoy=ventas_hoy, pedidos_hoy=pedidos_hoy, gasto_diario=gasto_diario, stock_bajo=stock_bajo, total_productos=total_productos, total_clientes=total_clientes, ingredientes_bajos=ingredientes_bajos)

@app.route('/productos', methods=['GET', 'POST'])
@login_requerido_empleado
def productos():
    conn = get_db()
    cursor = conn.cursor()
    if request.method == 'POST':
        accion = request.form.get('accion')
        producto_id = request.form.get('producto_id')
        if accion == 'reponer':
            cantidad = request.form.get('cantidad')
            if producto_id and cantidad:
                cursor.execute("UPDATE productos SET stock = stock + ? WHERE id = ?", (int(cantidad), int(producto_id)))
                conn.commit()
        else:
            nuevo_precio = request.form.get('precio')
            nuevo_precio_pedidosya = request.form.get('precio_pedidosya')
            if producto_id and nuevo_precio:
                cursor.execute("UPDATE productos SET precio = ? WHERE id = ?", (float(nuevo_precio), int(producto_id)))
                if nuevo_precio_pedidosya:
                    cursor.execute("UPDATE productos SET precio_pedidosya = ? WHERE id = ?", (float(nuevo_precio_pedidosya), int(producto_id)))
                conn.commit()
    cursor.execute("SELECT id, nombre, categoria, precio, stock, COALESCE(precio_pedidosya, 0) FROM productos")
    productos_raw = cursor.fetchall()
    productos = sorted(productos_raw, key=lambda p: (orden_importancia(p[1]), p[1]))
    conn.close()
    return render_template('productos.html', productos=productos, empleado=es_empleado())
@app.route('/resetear_stock', methods=['POST'])
@login_requerido
def resetear_stock():
    conn = get_db()
    cursor = conn.cursor()

    # Ponemos en 0 el stock de TODOS los productos
    cursor.execute("UPDATE productos SET stock = 0")

    # Volvemos a poner en 9999 los productos de venta libre (combos, papas, postres)
    cursor.execute('''UPDATE productos SET stock = 9999 WHERE LOWER(nombre) IN (
        'shawarma', 'falafel', 'combo falafel', 'combo fatay + papas', 
        'combo shaw papas', 'combo shawarma + papas', 'combo kebbe + papas', 
        'combo falafel + papas', 'combo fatay + papas', 'combo humus + papas', 
        '4 fatay + papas', 'nuggets/papas', 'papas fritas (combo)', 'papas fritas', 
        '2 baklava pistacho + baileys', 'baklava + baileys', 
        'baklava royal (2) + baileys', 'copa helado', 'adicional de pan'
    )''')

    # Ponemos en 0 el stock de los ingredientes
    cursor.execute("UPDATE ingredientes SET stock_actual = 0")

    conn.commit()
    conn.close()
    return redirect(url_for('productos'))

@app.route('/agregar_producto', methods=['POST'])
@login_requerido
def agregar_producto():
    nombre = request.form.get('nombre')
    categoria = request.form.get('categoria')
    precio = request.form.get('precio')
    stock = request.form.get('stock')
    if nombre and categoria and precio and stock:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO productos (nombre, categoria, precio, stock, stock_minimo) VALUES (?, ?, ?, ?, ?)", (nombre, categoria, float(precio), int(stock), 10))
        conn.commit()
        conn.close()
    return redirect(url_for('productos'))

@app.route('/stock', methods=['GET', 'POST'])
@login_requerido_empleado
def stock():
    conn = get_db()
    cursor = conn.cursor()
    if request.method == 'POST':
        accion = request.form.get('accion')
        if accion == 'reset':
            cursor.execute("UPDATE ingredientes SET stock_actual = 0")
            conn.commit()
        else:
            ingrediente_id = request.form.get('ingrediente_id')
            cantidad = request.form.get('cantidad')
            if ingrediente_id and cantidad:
                cantidad = float(cantidad)
                if accion == 'sumar': cursor.execute("UPDATE ingredientes SET stock_actual = stock_actual + ? WHERE id = ?", (cantidad, ingrediente_id))
                elif accion == 'restar': cursor.execute("UPDATE ingredientes SET stock_actual = stock_actual - ? WHERE id = ?", (cantidad, ingrediente_id))
                elif accion == 'fijar': cursor.execute("UPDATE ingredientes SET stock_actual = ? WHERE id = ?", (cantidad, ingrediente_id))
                conn.commit()
    cursor.execute("SELECT * FROM ingredientes ORDER BY categoria, nombre")
    ingredientes = cursor.fetchall()
    conn.close()
    return render_template('stock.html', ingredientes=ingredientes, empleado=es_empleado())

@app.route('/ventas', methods=['GET', 'POST'])
@login_requerido_empleado
def ventas():
    conn = get_db()
    cursor = conn.cursor()
    comanda = None
    if request.method == 'POST':
        carrito_json = request.form.get('carrito')
        cliente_id = request.form.get('cliente_id')
        metodo_pago = request.form.get('metodo_pago')
        monto_efectivo = float(request.form.get('monto_efectivo') or 0)
        monto_mercadopago = float(request.form.get('monto_mercadopago') or 0)
        canjear_puntos = request.form.get('canjear_puntos') == 'on'
        origen = request.form.get('origen', 'empleado')
        if origen not in ('empleado', 'pedidosya'):
            origen = 'empleado'
        if carrito_json and metodo_pago:
            carrito = json.loads(carrito_json)
            total_general = 0
            for item in carrito:
                producto_id = int(item['id'])
                cantidad = int(item['cantidad'])
                cursor.execute("SELECT nombre, precio, stock FROM productos WHERE id = ?", (producto_id,))
                producto = cursor.fetchone()
                if item['nombre'].lower() != 'x mayor' and (not producto or producto[2] < cantidad):
                    conn.close()
                    return "Error: stock insuficiente para " + item['nombre'], 400
                
                if origen == 'pedidosya':
                    total_general += (producto[2] if producto[2] > 0 else producto[1]) * cantidad
                else:
                    total_general += producto[1] * cantidad
            
            descuento_aplicado = 0
            puntos_a_descontar = 0
            if canjear_puntos and cliente_id:
                cursor.execute("SELECT puntos FROM clientes WHERE id = ?", (int(cliente_id),))
                fila = cursor.fetchone()
                if fila and fila[0] >= 100:
                    bloques_disponibles = fila[0] // 100
                    bloques_por_compra = int(total_general) // 1000
                    bloques = min(bloques_disponibles, bloques_por_compra)
                    if bloques > 0:
                        descuento_aplicado = bloques * 1000
                        puntos_a_descontar = bloques * 100
                        total_general = total_general - descuento_aplicado
            total_original = total_general + descuento_aplicado
            factor = (total_general / total_original) if (descuento_aplicado > 0 and total_original > 0) else 1.0
            cursor.execute("SELECT COALESCE(MAX(numero_pedido), 0) + 1 FROM ventas")
            numero_pedido = cursor.fetchone()[0]
            for item in carrito:
                producto_id = int(item['id'])
                cantidad = int(item['cantidad'])
                cursor.execute("SELECT nombre, precio, COALESCE(precio_pedidosya, 0) FROM productos WHERE id = ?", (producto_id,))
                producto = cursor.fetchone()
                
                if origen == 'pedidosya':
                    precio_unitario = producto[2] if producto[2] > 0 else producto[1]
                    item['precio'] = precio_unitario
                else:
                    precio_unitario = producto[1]

                total_item = round(precio_unitario * cantidad * factor, 2)
                
                notas_completas = item.get('notas', '')
                if descuento_aplicado > 0:
                    notas_completas += (" | " if notas_completas else "") + f"Descuento puntos: ${descuento_aplicado}"
                
                cursor.execute('''INSERT INTO ventas (producto_id, cantidad, total, metodo_pago, notas, cliente_id, tipo_origen, numero_pedido, impreso, monto_efectivo, monto_mercadopago, fecha) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?, ?)''', (producto_id, cantidad, total_item, metodo_pago, notas_completas, cliente_id if cliente_id else None, origen, numero_pedido, monto_efectivo, monto_mercadopago, get_fecha_operativa()))
                
                if item['nombre'].lower() == 'x mayor':
                    continue
                cursor.execute("SELECT ingrediente_id, cantidad FROM recetas WHERE producto_id = ?", (producto_id,))
                receta = cursor.fetchall()
                if receta:
                    for ing_id, cantidad_ing in receta:
                        total_a_descontar = cantidad_ing * cantidad
                        cursor.execute("UPDATE ingredientes SET stock_actual = stock_actual - ? WHERE id = ?", (total_a_descontar, ing_id))
                else:
                    cursor.execute('UPDATE productos SET stock = stock - ? WHERE id = ?', (cantidad, producto_id))

            if cliente_id:
                puntos_sumados = int(total_general / 1000)
                if puntos_a_descontar > 0:
                    cursor.execute('''UPDATE clientes SET total_compras = total_compras + ?, cantidad_pedidos = cantidad_pedidos + 1, puntos = puntos + ? - ? WHERE id = ?''', (total_general, puntos_sumados, puntos_a_descontar, int(cliente_id)))
                    cursor.execute('''INSERT INTO movimientos_puntos (cliente_id, puntos, tipo, motivo) VALUES (?, ?, 'resta', ?)''', (int(cliente_id), -puntos_a_descontar, f'Canje de puntos: ${descuento_aplicado} de descuento'))
                else:
                    cursor.execute('''UPDATE clientes SET total_compras = total_compras + ?, cantidad_pedidos = cantidad_pedidos + 1, puntos = puntos + ? WHERE id = ?''', (total_general, puntos_sumados, int(cliente_id)))
                if puntos_sumados > 0:
                    cursor.execute('''INSERT INTO movimientos_puntos (cliente_id, puntos, tipo, motivo) VALUES (?, ?, 'suma', 'Compra en local')''', (int(cliente_id), puntos_sumados))
            conn.commit()
            nombre_cliente = "Sin cliente"
            if cliente_id:
                cursor.execute("SELECT nombre FROM clientes WHERE id = ?", (int(cliente_id),))
                fila_cli = cursor.fetchone()
                if fila_cli:
                    nombre_cliente = fila_cli[0]
            comanda = {'pedido_id': numero_pedido, 'fecha': datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 'productos_comanda': carrito, 'total': total_general, 'descuento': descuento_aplicado, 'metodo_pago': metodo_pago, 'cliente': nombre_cliente}
    hoy = get_fecha_operativa().split(' ')[0]
    cursor.execute('''SELECT v.id, p.nombre, v.cantidad, v.total, v.metodo_pago, v.notas, v.fecha, c.nombre as cliente_nombre FROM ventas v JOIN productos p ON v.producto_id = p.id LEFT JOIN clientes c ON v.cliente_id = c.id WHERE date(v.fecha) = ? ORDER BY v.fecha DESC''', (hoy,))
    ventas = cursor.fetchall()
    cursor.execute("SELECT id, nombre, precio, categoria FROM productos WHERE categoria != 'Oculto'")
    productos_raw = cursor.fetchall()

    def get_grupo_venta(nombre, cat_original):
        n = nombre.lower()
        c = cat_original.lower() if cat_original else ''
        if 'cerveza' in n or 'cervezas' in c: return 3, 'CERVEZAS'
        if 'vino' in n or 'vino' in c: return 5, 'VINOS'
        if 'postre' in c or 'dedito' in n or 'baklava' in n or 'helado' in n: return 4, 'POSTRES'
        if 'jugo' in n or 'smudis' in n: return 2, 'JUGOS'
        if 'coca' in n or 'sprite' in n or 'fanta' in n or 'soda' in n or 'agua' in n or 'gaseosa' in n: return 1, 'GASEOSAS'
        if 'fernet' in n or 'gin' in n or 'baileys' in n or 'gancia' in n or 'spritz' in n or 'anis' in n or 'aperitivo' in n or 'bebidas con alcohol' in c: return 6, 'VARIOS'
        return 0, 'COMIDA'

    def get_prioridad_comida(nombre):
        n = nombre.lower().strip()
        if n == 'shawarma': return 1
        if n == 'falafel': return 2
        if n == 'fatay': return 3
        if n == 'humus': return 4
        if n == 'kebbe': return 5
        if n == 'papas fritas': return 6
        if 'combo' in n: return 8
        if 'pan' in n or 'x mayor' in n or 'adicional' in n: return 9
        return 7

    productos_ordenados = sorted(productos_raw, key=lambda p: (get_grupo_venta(p[1], p[3])[0], get_prioridad_comida(p[1]) if get_grupo_venta(p[1], p[3])[0] == 0 else 0, p[1]))
    productos = [(p[0], p[1], p[2], get_emoji(p[1]), get_grupo_venta(p[1], p[3])[1]) for p in productos_ordenados]
    cursor.execute("SELECT id, nombre, puntos FROM clientes ORDER BY nombre")
    clientes = cursor.fetchall()
    conn.close()
    return render_template('ventas.html', ventas=ventas, productos=productos, clientes=clientes, comanda=comanda, empleado=es_empleado())

@app.route('/gastos', methods=['GET', 'POST'])
@login_requerido_empleado
def gastos():
    conn = get_db()
    cursor = conn.cursor()
    if request.method == 'POST':
        concepto = request.form.get('concepto')
        monto = request.form.get('monto')
        categoria = request.form.get('categoria')
        if concepto and monto and categoria:
            cursor.execute('INSERT INTO gastos (concepto, monto, categoria) VALUES (?, ?, ?)', (concepto, float(monto), categoria))
            conn.commit()
    cursor.execute('''SELECT id, concepto, monto, categoria, fecha FROM gastos WHERE date(fecha) = date('now') ORDER BY fecha DESC''')
    gastos = cursor.fetchall()
    cursor.execute("SELECT COALESCE(SUM(monto), 0) FROM gastos WHERE date(fecha) = date('now')")
    total_gastos = cursor.fetchone()[0]
    conn.close()
    return render_template('gastos.html', gastos=gastos, total_gastos=total_gastos, empleado=es_empleado())

@app.route('/gastos_fijos', methods=['GET', 'POST'])
@login_requerido
def gastos_fijos():
    conn = get_db()
    cursor = conn.cursor()
    if request.method == 'POST':
        accion = request.form.get('accion')
        if accion == 'agregar':
            concepto = request.form.get('concepto')
            monto = request.form.get('monto')
            if concepto and monto:
                cursor.execute("INSERT INTO gastos_fijos (concepto, monto_mensual) VALUES (?, ?)", (concepto, float(monto)))
                conn.commit()
        elif accion == 'eliminar':
            gasto_id = request.form.get('gasto_id')
            if gasto_id:
                cursor.execute("DELETE FROM gastos_fijos WHERE id = ?", (gasto_id,))
                conn.commit()
        elif accion == 'editar':
            gasto_id = request.form.get('gasto_id')
            monto = request.form.get('monto')
            if gasto_id and monto:
                cursor.execute("UPDATE gastos_fijos SET monto_mensual = ? WHERE id = ?", (float(monto), int(gasto_id)))
                conn.commit()
    cursor.execute("SELECT * FROM gastos_fijos ORDER BY monto_mensual DESC")
    gastos = cursor.fetchall()
    cursor.execute("SELECT SUM(monto_mensual) FROM gastos_fijos")
    total = cursor.fetchone()[0] or 0
    conn.close()
    return render_template('gastos_fijos.html', gastos=gastos, total=total)

@app.route('/contador')
@login_requerido
def contador():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT COALESCE(SUM(total), 0) FROM ventas WHERE strftime('%m', fecha) = strftime('%m', 'now')")
    ingresos_mes = cursor.fetchone()[0]
    cursor.execute("SELECT COALESCE(SUM(total), 0) FROM ventas WHERE date(fecha) = date('now')")
    ingresos_hoy = cursor.fetchone()[0]
    cursor.execute("SELECT SUM(monto_mensual) FROM gastos_fijos")
    gastos_fijos_val = cursor.fetchone()[0] or 0
    cursor.execute("SELECT COALESCE(SUM(monto), 0) FROM gastos WHERE strftime('%m', fecha) = strftime('%m', 'now')")
    gastos_variables = cursor.fetchone()[0]
    total_gastos = gastos_fijos_val + gastos_variables
    balance = ingresos_mes - total_gastos
    iva_estimado = ingresos_mes * 0.21
    iibb_estimado = ingresos_mes * 0.035
    cursor.execute("SELECT date(fecha) as dia, SUM(total) as total FROM ventas WHERE date(fecha) >= date('now', '-7 days') GROUP BY date(fecha) ORDER BY fecha DESC")
    ventas_semana = cursor.fetchall()
    conn.close()
    return render_template('contador.html', ingresos_mes=ingresos_mes, ingresos_hoy=ingresos_hoy, gastos_fijos=gastos_fijos_val, gastos_variables=gastos_variables, total_gastos=total_gastos, balance=balance, iva_estimado=iva_estimado, iibb_estimado=iibb_estimado, ventas_semana=ventas_semana)

@app.route('/informe')
@login_requerido
def informe():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT COALESCE(SUM(total), 0) FROM ventas WHERE date(fecha) = date('now')")
    ventas_hoy = cursor.fetchone()[0]
    cursor.execute("SELECT COALESCE(SUM(total), 0) FROM ventas WHERE date(fecha) = date('now', '-1 day')")
    ventas_ayer = cursor.fetchone()[0]
    cursor.execute("SELECT SUM(monto_mensual) / 16 FROM gastos_fijos")
    gasto_diario = cursor.fetchone()[0]
    cursor.execute("SELECT date(fecha) as dia, SUM(total) as total, COUNT(*) as pedidos FROM ventas WHERE date(fecha) >= date('now', '-14 days') GROUP BY date(fecha) ORDER BY dia DESC")
    dias_raw = cursor.fetchall()
    historial = []
    for dia in dias_raw:
        fecha = dia[0]
        total = dia[1]
        pedidos = dia[2]
        
        # Buscamos desglose por método de pago (sin importar mayúsculas)
        cursor.execute("SELECT LOWER(metodo_pago), SUM(total) FROM ventas WHERE date(fecha) = ? GROUP BY LOWER(metodo_pago)", (fecha,))
        metodos = dict(cursor.fetchall())
        ef = metodos.get('efectivo', 0)
        mp = metodos.get('mercadopago', 0)
        py = metodos.get('pedidosya', 0)
        mixto = metodos.get('mixto', 0)
        
        # Buscamos si hay cierre de caja de ese día
        cursor.execute("SELECT * FROM cierres_caja WHERE date(fecha) = ?", (fecha,))
        cierre = cursor.fetchone()
        
        cierre_info = None
        if cierre:
            cierre_info = {
                'efectivo_esperado': cierre[2],
                'efectivo_contado': cierre[3],
                'mp_esperado': cierre[4],
                'mp_contado': cierre[5],
                'dif_efectivo': cierre[6],
                'dif_mp': cierre[7],
                'total_esperado': cierre[8],
                'total_contado': cierre[9],
                'dif_total': cierre[10],
                'obs': cierre[11]
            }
            # (El desglose de arriba ya se calcula de las ventas reales)
        cursor.execute("SELECT p.nombre, SUM(v.cantidad) as cantidad, SUM(v.total) as total FROM ventas v JOIN productos p ON v.producto_id = p.id WHERE date(v.fecha) = ? GROUP BY p.id ORDER BY total DESC", (fecha,))
        productos = cursor.fetchall()
        historial.append({
            'fecha': fecha, 
            'total': total, 
            'pedidos': pedidos, 
            'efectivo': ef,
            'mp': mp,
            'py': py,
            'mixto': mixto,
            'cierre': cierre_info,
            'productos': [{'nombre': p[0], 'cantidad': p[1], 'total': p[2]} for p in productos]
        })
    cursor.execute("SELECT COALESCE(SUM(total), 0), COUNT(DISTINCT numero_pedido) FROM ventas WHERE tipo_origen = 'pedidosya' AND date(fecha) = date('now')")
    fila_py = cursor.fetchone()
    py_vendido = fila_py[0]
    py_pedidos = fila_py[1]
    py_comision = py_vendido * COMISION_PEDIDOSYA
    py_neto = py_vendido - py_comision
    cursor.execute("SELECT date(fecha) as dia, SUM(total) as total, COUNT(DISTINCT numero_pedido) as pedidos FROM ventas WHERE tipo_origen = 'pedidosya' AND date(fecha) >= date('now', '-14 days') GROUP BY date(fecha) ORDER BY dia DESC")
    py_historial = cursor.fetchall()
    conn.close()
    return render_template('informe.html', ventas_hoy=ventas_hoy, ventas_ayer=ventas_ayer, gasto_diario=gasto_diario, historial=historial, py_vendido=py_vendido, py_pedidos=py_pedidos, py_comision=py_comision, py_neto=py_neto, py_historial=py_historial, py_comision_pct=int(COMISION_PEDIDOSYA * 100))

@app.route('/informe/borrar_dia/<fecha>', methods=['POST'])
@login_requerido
def informe_borrar_dia(fecha):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM ventas WHERE date(fecha) = ?", (fecha,))
    borradas = cursor.rowcount
    conn.commit()
    conn.close()
    print(f"OK: se borraron {borradas} ventas del dia {fecha}")
    return redirect(url_for('informe'))

@app.route('/api/nuevo_cliente', methods=['POST'])
@login_requerido_empleado
def api_nuevo_cliente():
    nombre = request.form.get('nombre', '').strip()
    telefono = request.form.get('telefono', '').strip()
    if not nombre:
        return json.dumps({"ok": False, "error": "Falta el nombre"})
    conn = get_db()
    cursor = conn.cursor()
    
    # Solo verificamos si existe si escribieron un teléfono real
    if telefono:
        cursor.execute("SELECT id FROM clientes WHERE telefono = ?", (telefono,))
        existente = cursor.fetchone()
        if existente:
            conn.close()
            return json.dumps({"ok": False, "error": "Ya existe un cliente con ese telefono", "id": existente[0]})
            
    cursor.execute("INSERT INTO clientes (nombre, telefono, total_compras, cantidad_pedidos, puntos) VALUES (?, ?, 0, 0, 0)", (nombre, telefono))
    nuevo_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return json.dumps({"ok": True, "id": nuevo_id, "nombre": nombre})

@app.route('/clientes', methods=['GET', 'POST'])
@login_requerido
def clientes():
    conn = get_db()
    cursor = conn.cursor()
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        telefono = request.form.get('telefono')
        if nombre and telefono:
            cursor.execute("INSERT INTO clientes (nombre, telefono) VALUES (?, ?)", (nombre, telefono))
            conn.commit()
    cursor.execute("SELECT id, nombre, telefono, total_compras, cantidad_pedidos, puntos FROM clientes ORDER BY total_compras DESC")
    clientes = cursor.fetchall()
    conn.close()
    return render_template('clientes.html', clientes=clientes)

@app.route('/eliminar_venta/<int:venta_id>', methods=['POST'])
@login_requerido
def eliminar_venta(venta_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT producto_id, cantidad FROM ventas WHERE id = ?", (venta_id,))
    venta = cursor.fetchone()
    if venta:
        producto_id = venta['producto_id']
        cantidad = venta['cantidad']
        cursor.execute("SELECT ingrediente_id, cantidad FROM recetas WHERE producto_id = ?", (producto_id,))
        receta = cursor.fetchall()
        if receta:
            for ing_id, cantidad_ing in receta:
                total_a_reponer = cantidad_ing * cantidad
                cursor.execute("UPDATE ingredientes SET stock_actual = stock_actual + ? WHERE id = ?", (total_a_reponer, ing_id))
        else:
            cursor.execute("UPDATE productos SET stock = stock + ? WHERE id = ?", (cantidad, producto_id))
        cursor.execute("DELETE FROM ventas WHERE id = ?", (venta_id,))
        conn.commit()
    conn.close()
    return redirect(url_for('ventas'))

@app.route('/eliminar_cliente/<int:cliente_id>', methods=['POST'])
@login_requerido
def eliminar_cliente(cliente_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM clientes WHERE id = ?", (cliente_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('clientes'))

@app.route('/cliente/<int:cliente_id>')
@login_requerido
def cliente_detalle(cliente_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nombre, telefono, total_compras, cantidad_pedidos, puntos FROM clientes WHERE id = ?", (cliente_id,))
    cliente = cursor.fetchone()
    if not cliente:
        conn.close()
        return "Cliente no encontrado", 404
    cursor.execute("SELECT v.id, p.nombre, v.cantidad, v.total, v.metodo_pago, v.notas, v.fecha FROM ventas v JOIN productos p ON v.producto_id = p.id WHERE v.cliente_id = ? ORDER BY v.fecha DESC", (cliente_id,))
    compras = cursor.fetchall()
    cursor.execute("SELECT puntos, tipo, motivo, fecha FROM movimientos_puntos WHERE cliente_id = ? ORDER BY fecha DESC LIMIT 20", (cliente_id,))
    movimientos = cursor.fetchall()
    conn.close()
    return render_template('cliente_detalle.html', cliente=cliente, compras=compras, movimientos=movimientos)

@app.route('/proveedores')
@login_requerido
def proveedores():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM proveedores")
    proveedores = cursor.fetchall()
    conn.close()
    return render_template('proveedores.html', proveedores=proveedores)

@app.route('/agregar_proveedor', methods=['POST'])
@login_requerido
def agregar_proveedor():
    nombre = request.form.get('nombre')
    telefono = request.form.get('telefono')
    productos = request.form.get('productos')
    if nombre and telefono and productos:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO proveedores (nombre, telefono, productos) VALUES (?, ?, ?)", (nombre, telefono, productos))
        conn.commit()
        conn.close()
    return redirect(url_for('proveedores'))

@app.route('/eliminar_proveedor/<int:proveedor_id>', methods=['POST'])
@login_requerido
def eliminar_proveedor(proveedor_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM proveedores WHERE id = ?", (proveedor_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('proveedores'))

@app.route('/chat', methods=['GET', 'POST'])
@login_requerido
def chat():
    respuesta = ""
    pregunta = ""
    if request.method == 'POST':
        pregunta = request.form.get('pregunta', '')
        if pregunta:
            pregunta_con_formato = pregunta + "\n\n[INSTRUCCIÓN DE SISTEMA: Responde en texto plano, sin usar tablas, sin usar negritas (**), sin usar títulos (##) y sin formato Markdown. Usá párrafos simples y viñetas con guiones si es necesario.]"
            respuesta = preguntar_deepseek(pregunta_con_formato)
    return render_template('chat.html', respuesta=respuesta, pregunta=pregunta)

@app.route('/pedido')
def pedido_cliente():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nombre, precio, categoria FROM productos WHERE categoria != 'Oculto'")
    productos_raw = cursor.fetchall()

    def get_grupo_venta(nombre, cat_original):
        n = nombre.lower()
        c = cat_original.lower() if cat_original else ''
        if 'cerveza' in n or 'cervezas' in c: return 3, 'CERVEZAS'
        if 'vino' in n or 'vino' in c: return 5, 'VINOS'
        if 'postre' in c or 'dedito' in n or 'baklava' in n or 'helado' in n: return 4, 'POSTRES'
        if 'jugo' in n or 'smudis' in n: return 2, 'JUGOS'
        if 'coca' in n or 'sprite' in n or 'fanta' in n or 'soda' in n or 'agua' in n or 'gaseosa' in n: return 1, 'GASEOSAS'
        if 'fernet' in n or 'gin' in n or 'baileys' in n or 'gancia' in n or 'spritz' in n or 'anis' in n or 'aperitivo' in n or 'bebidas con alcohol' in c: return 6, 'VARIOS'
        return 0, 'COMIDA'

    def get_prioridad_comida(nombre):
        n = nombre.lower().strip()
        if n == 'shawarma': return 1
        if n == 'falafel': return 2
        if n == 'fatay': return 3
        if n == 'humus': return 4
        if n == 'kebbe': return 5
        if n == 'papas fritas': return 6
        if 'combo' in n: return 8
        if 'pan' in n or 'x mayor' in n or 'adicional' in n: return 9
        return 7

    productos_ordenados = sorted(productos_raw, key=lambda p: (get_grupo_venta(p[1], p[3])[0], get_prioridad_comida(p[1]) if get_grupo_venta(p[1], p[3])[0] == 0 else 0, p[1]))
    productos_json = json.dumps([{"id": p[0], "nombre": p[1], "precio": p[2], "categoria": get_grupo_venta(p[1], p[3])[1]} for p in productos_ordenados])
    conn.close()
    return render_template('pedido_cliente.html', productos_json=productos_json)

@app.route('/pagar_pedido', methods=['POST'])
def pagar_pedido():
    nombre = request.form.get('nombre')
    telefono = request.form.get('telefono')
    carrito_json = request.form.get('carrito')
    if not carrito_json:
        return "Faltan datos", 400
    carrito = json.loads(carrito_json)
    total = sum(float(item['precio']) * int(item['cantidad']) for item in carrito)
    import random
    referencia = f"PED-{datetime.now().strftime('%Y%m%d%H%M%S')}-{random.randint(1000, 9999)}"
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''INSERT INTO pedidos_pendientes (referencia, nombre, telefono, carrito, total, estado) VALUES (?, ?, ?, ?, ?, 'pendiente')''', (referencia, nombre, telefono, carrito_json, total))
    conn.commit()
    conn.close()
    items = [{"title": item['nombre'], "quantity": int(item['cantidad']), "unit_price": float(item['precio']), "currency_id": "ARS"} for item in carrito]
    preference_data = {"items": items, "back_urls": {"success": "https://sistema.mdk-shawarma.com/pago_exitoso", "failure": "https://sistema.mdk-shawarma.com/pago_fallido", "pending": "https://sistema.mdk-shawarma.com/pago_pendiente"}, "auto_return": "approved", "external_reference": referencia, "statement_descriptor": "MDK SHAWARMA"}
    try:
        preference_response = mp_sdk.preference().create(preference_data)
        preference = preference_response["response"]
        return redirect(preference['init_point'])
    except Exception as e:
        return f"Error al crear el pago: {str(e)}", 500

@app.route('/pago_exitoso')
def pago_exitoso():
    payment_id = request.args.get('payment_id')
    external_reference = request.args.get('external_reference')
    if not external_reference:
        return "Faltan datos del pedido", 400
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM pedidos_pendientes WHERE referencia = ?", (external_reference,))
    pedido = cursor.fetchone()
    if not pedido:
        conn.close()
        return "Pedido no encontrado", 404
    if pedido['estado'] == 'completado':
        conn.close()
        return render_template('pago_exitoso.html', nombre=pedido['nombre'], ya_procesado=True)
    try:
        if payment_id:
            payment_info = mp_sdk.payment().get(payment_id)
            status = payment_info["response"]["status"]
            if status != "approved":
                return redirect(url_for('pago_pendiente'))
    except: pass
    cursor.execute('''UPDATE pedidos_pendientes SET estado = 'completado', payment_id = ? WHERE referencia = ?''', (payment_id, external_reference))
    carrito = json.loads(pedido['carrito'])
    nombre = pedido['nombre']
    telefono = pedido['telefono']
    total_general = 0
    cursor.execute("SELECT id FROM clientes WHERE telefono = ?", (telefono,))
    cliente = cursor.fetchone()
    if cliente:
        cliente_id = cliente[0]
    else:
        nombre_con_año = f"{nombre} Cliente {datetime.now().year}"
        cursor.execute("INSERT INTO clientes (nombre, telefono) VALUES (?, ?)", (nombre_con_año, telefono))
        cliente_id = cursor.lastrowid
    cursor.execute("SELECT COALESCE(MAX(numero_pedido), 0) + 1 FROM ventas")
    numero_pedido = cursor.fetchone()[0]
    for item in carrito:
        producto_id = int(item['id'])
        cantidad = int(item['cantidad'])
        cursor.execute("SELECT nombre, precio, stock FROM productos WHERE id = ?", (producto_id,))
        producto = cursor.fetchone()
        if not producto: continue
        total_item = producto[1] * cantidad
        total_general += total_item
        notas_completas = f"Pago: mercadopago (ONLINE) | Pago ID: {payment_id}"
        if item.get('notas'): notas_completas += f" | {item['notas']}"
        cursor.execute('''INSERT INTO ventas (producto_id, cantidad, total, metodo_pago, notas, cliente_id, tipo_origen, numero_pedido, impreso) VALUES (?, ?, ?, 'mercadopago', ?, ?, 'qr', ?, 0)''', (producto_id, cantidad, total_item, notas_completas, cliente_id, numero_pedido))
        
        cursor.execute("SELECT ingrediente_id, cantidad FROM recetas WHERE producto_id = ?", (producto_id,))
        receta = cursor.fetchall()
        if receta:
            for ing_id, cantidad_ing in receta:
                total_a_descontar = cantidad_ing * cantidad
                cursor.execute("UPDATE ingredientes SET stock_actual = stock_actual - ? WHERE id = ?", (total_a_descontar, ing_id))
        else:
            cursor.execute('UPDATE productos SET stock = stock - ? WHERE id = ?', (cantidad, producto_id))

    puntos_sumados = int(total_general / 1000)
    cursor.execute('''UPDATE clientes SET total_compras = total_compras + ?, cantidad_pedidos = cantidad_pedidos + 1, puntos = puntos + ? WHERE id = ?''', (total_general, puntos_sumados, cliente_id))
    if puntos_sumados > 0:
        cursor.execute('''INSERT INTO movimientos_puntos (cliente_id, puntos, tipo, motivo) VALUES (?, ?, 'suma', 'Pedido por QR (MercadoPago)')''', (cliente_id, puntos_sumados))
    conn.commit()
    conn.close()
    return render_template('pago_exitoso.html', nombre=nombre, numero_pedido=numero_pedido, ya_procesado=False)

@app.route('/pago_fallido')
def pago_fallido():
    return render_template('pago_fallido.html')

@app.route('/pago_pendiente')
def pago_pendiente():
    return render_template('pago_pendiente.html')

@app.route('/nuevo_pedido', methods=['POST'])
def nuevo_pedido():
    nombre = request.form.get('nombre')
    telefono = request.form.get('telefono')
    tipo_servicio = request.form.get('tipo_servicio')
    metodo_pago = request.form.get('metodo_pago')
    notas = request.form.get('notas', '')
    carrito_json = request.form.get('carrito')
    if not nombre or not telefono or not carrito_json:
        return "Faltan datos", 400
    carrito = json.loads(carrito_json)
    total_general = 0
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM clientes WHERE telefono = ?", (telefono,))
    cliente = cursor.fetchone()
    if cliente:
        cliente_id = cliente[0]
    else:
        nombre_con_año = f"{nombre} Cliente {datetime.now().year}"
        cursor.execute("INSERT INTO clientes (nombre, telefono) VALUES (?, ?)", (nombre_con_año, telefono))
        cliente_id = cursor.lastrowid
    cursor.execute("SELECT COALESCE(MAX(numero_pedido), 0) + 1 FROM ventas")
    numero_pedido = cursor.fetchone()[0]
    for item in carrito:
        producto_id = int(item['id'])
        cantidad = int(item['cantidad'])
        cursor.execute("SELECT nombre, precio, stock FROM productos WHERE id = ?", (producto_id,))
        producto = cursor.fetchone()
        if not producto:
            conn.close()
            return f"Error: producto no encontrado {item['nombre']}", 400
        total_item = producto[1] * cantidad
        total_general += total_item
        notas_completas = f"{tipo_servicio} | Pago: {metodo_pago}"
        if item.get('notas'): notas_completas += f" | {item['notas']}"
        if notas: notas_completas += f" | Sugerencia: {notas}"
        cursor.execute('''INSERT INTO ventas (producto_id, cantidad, total, metodo_pago, notas, cliente_id, tipo_origen, numero_pedido, impreso) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0)''', (producto_id, cantidad, total_item, metodo_pago, notas_completas, cliente_id, 'qr', numero_pedido))
        
        cursor.execute("SELECT ingrediente_id, cantidad FROM recetas WHERE producto_id = ?", (producto_id,))
        receta = cursor.fetchall()
        if receta:
            for ing_id, cantidad_ing in receta:
                total_a_descontar = cantidad_ing * cantidad
                cursor.execute("UPDATE ingredientes SET stock_actual = stock_actual - ? WHERE id = ?", (total_a_descontar, ing_id))
        else:
            cursor.execute('UPDATE productos SET stock = stock - ? WHERE id = ?', (cantidad, producto_id))

    puntos_sumados = int(total_general / 1000)
    cursor.execute('''UPDATE clientes SET total_compras = total_compras + ?, cantidad_pedidos = cantidad_pedidos + 1, puntos = puntos + ? WHERE id = ?''', (total_general, puntos_sumados, cliente_id))
    if puntos_sumados > 0:
        cursor.execute('''INSERT INTO movimientos_puntos (cliente_id, puntos, tipo, motivo) VALUES (?, ?, 'suma', 'Pedido por QR')''', (cliente_id, puntos_sumados))
    
    conn.commit()

    cursor.execute("""
        SELECT COUNT(*) FROM ventas 
        WHERE date(fecha) = date('now') 
        AND tipo_origen = 'qr' 
        AND impreso = 0
    """)
    pedidos_en_cola = cursor.fetchone()[0]
    demora_minutos = pedidos_en_cola * 7
    conn.close()
    return render_template('pedido_confirmado.html', nombre=nombre, numero_pedido=numero_pedido, demora=demora_minutos)

@app.route('/api/pedidos_nuevos')
@login_requerido_empleado
def api_pedidos_nuevos():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT v.numero_pedido, p.nombre as producto, v.cantidad, v.total, v.fecha, v.metodo_pago, v.notas
    FROM ventas v
    JOIN productos p ON v.producto_id = p.id
    WHERE v.tipo_origen = 'qr'
    AND v.impreso = 0
    AND v.fecha >= datetime('now', '-5 minutes', 'localtime')
    ORDER BY v.id DESC
    """)
    pedidos = cursor.fetchall()
    conn.close()
    pedidos_agrupados = {}
    for p in pedidos:
        num = p['numero_pedido']
        if num not in pedidos_agrupados:
            es_pagado = 'ONLINE' in (p['notas'] or '')
            pedidos_agrupados[num] = {
                'numero_pedido': num,
                'productos': [],
                'total': 0,
                'fecha': p['fecha'],
                'metodo_pago': p['metodo_pago'],
                'pagado': es_pagado
            }
        pedidos_agrupados[num]['productos'].append(f"{p['producto']} x{p['cantidad']}")
        pedidos_agrupados[num]['total'] += p['total']
    return json.dumps(list(pedidos_agrupados.values()))

@app.route('/api/pedidos_para_imprimir')
@login_requerido_empleado
def api_pedidos_para_imprimir():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT v.id, v.numero_pedido, v.cantidad, v.total, v.metodo_pago, v.notas, v.fecha, p.nombre as producto, c.nombre as cliente
    FROM ventas v
    JOIN productos p ON v.producto_id = p.id
    LEFT JOIN clientes c ON v.cliente_id = c.id
    WHERE v.impreso = 0
    ORDER BY v.numero_pedido, v.id
    """)
    filas = cursor.fetchall()
    conn.close()
    pedidos = {}
    for f in filas:
        num = f['numero_pedido']
        if num not in pedidos:
            es_pagado = 'ONLINE' in (f['notas'] or '')
            pedidos[num] = {
                'numero_pedido': num,
                'fecha': f['fecha'],
                'metodo_pago': f['metodo_pago'],
                'pagado': es_pagado,
                'cliente': f['cliente'] or 'Sin cliente',
                'ids_venta': [],
                'items': [],
                'total': 0
            }
        pedidos[num]['ids_venta'].append(f['id'])
        pedidos[num]['items'].append({
            'cantidad': f['cantidad'],
            'producto': f['producto'],
            'notas': f['notas'] or ''
        })
        pedidos[num]['total'] += f['total']
    return json.dumps(list(pedidos.values()))

@app.route('/api/marcar_impreso', methods=['POST'])
@login_requerido_empleado
def api_marcar_impreso():
    ids_json = request.form.get('ids_venta')
    if not ids_json:
        return "Faltan datos", 400
    try:
        ids = json.loads(ids_json)
    except:
        return "Datos inválidos", 400
    conn = get_db()
    cursor = conn.cursor()
    for id_venta in ids:
        cursor.execute("UPDATE ventas SET impreso = 1 WHERE id = ?", (id_venta,))
    conn.commit()
    conn.close()
    return json.dumps({"ok": True, "marcados": len(ids)})

@app.route('/service-worker.js')
def service_worker():
    return send_from_directory('static', 'service-worker.js')

@app.route('/marketing', methods=['GET', 'POST'])
@login_requerido
def marketing():
    posteo = None
    if request.method == 'POST':
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.nombre 
            FROM ventas v 
            JOIN productos p ON v.producto_id = p.id 
            WHERE date(v.fecha) = date('now') 
            GROUP BY p.id 
            ORDER BY SUM(v.cantidad) DESC 
            LIMIT 1
        """)
        top_producto = cursor.fetchone()
        conn.close()
        
        producto_estrella = top_producto[0] if top_producto else "Shawarma"
        prompt = f"Actuá como community manager de 'MDK Shawarma', un local de take away de comida árabe en Ingeniero Maschwitz. El producto más vendido hoy fue: {producto_estrella}. Escribí un posteo corto para Instagram (máximo 3 oraciones). Usá emojis, invitá a pedir por WhatsApp y agregá 5 hashtags. Sé muy persuasivo y usá un tono amigable."
        posteo = preguntar_deepseek(prompt)
        
    return render_template('marketing.html', posteo=posteo)
@app.route('/recetas', methods=['GET', 'POST'])
@login_requerido
def recetas():
    conn = get_db()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        nombre_prod = request.form.get('nombre_producto', '').strip()
        nombre_ing = request.form.get('nombre_ingrediente', '').strip()
        cantidad = request.form.get('cantidad')
        unidad = request.form.get('unidad', 'kg').strip()
        
        if nombre_prod and nombre_ing and cantidad:
            # 1. Buscar o crear el Producto
            cursor.execute("SELECT id FROM productos WHERE LOWER(nombre) = LOWER(?)", (nombre_prod,))
            prod = cursor.fetchone()
            if prod:
                prod_id = prod[0]
            else:
                cursor.execute("INSERT INTO productos (nombre, categoria, precio, stock, stock_minimo) VALUES (?, 'Comidas', 0, 0, 0)", (nombre_prod,))
                prod_id = cursor.lastrowid

            # 2. Buscar o crear el Ingrediente
            cursor.execute("SELECT id FROM ingredientes WHERE LOWER(nombre) = LOWER(?)", (nombre_ing,))
            ing = cursor.fetchone()
            if ing:
                ing_id = ing[0]
            else:
                cursor.execute("INSERT INTO ingredientes (nombre, categoria, stock_actual, unidad, stock_minimo) VALUES (?, 'General', 0, ?, 0)", (nombre_ing, unidad))
                ing_id = cursor.lastrowid

            # 3. Guardar la receta
            cursor.execute("DELETE FROM recetas WHERE producto_id = ? AND ingrediente_id = ?", (prod_id, ing_id))
            cursor.execute("INSERT INTO recetas (producto_id, ingrediente_id, cantidad) VALUES (?, ?, ?)", (prod_id, ing_id, float(cantidad)))
            conn.commit()
    
    # Traemos las recetas armadas para mostrarlas en la tabla
    cursor.execute('''
        SELECT p.nombre as producto, i.nombre as ingrediente, r.cantidad, i.unidad, r.id
        FROM recetas r
        JOIN productos p ON r.producto_id = p.id
        JOIN ingredientes i ON r.ingrediente_id = i.id
        ORDER BY p.nombre, i.nombre
    ''')
    recetas_armadas = cursor.fetchall()
    
    conn.close()
    return render_template('recetas.html', recetas=recetas_armadas)

@app.route('/eliminar_receta/<int:receta_id>', methods=['POST'])
@login_requerido
def eliminar_receta(receta_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM recetas WHERE id = ?", (receta_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('recetas'))


@app.route('/sociedad', methods=['GET', 'POST'])
@login_requerido
def sociedad():
    conn = get_db()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        accion = request.form.get('accion')
        if accion == 'nuevo_mes':
            mes_nombre = request.form.get('mes_nombre')
            anio_mes = request.form.get('anio_mes')
            
            # 1. Facturacion total del mes
            cursor.execute("SELECT COALESCE(SUM(total), 0) FROM ventas WHERE strftime('%Y-%m', fecha) = ?", (anio_mes,))
            facturacion = cursor.fetchone()[0]
            
            # 2. Gastos (Variables + Fijos)
            cursor.execute("SELECT COALESCE(SUM(monto), 0) FROM gastos WHERE strftime('%Y-%m', fecha) = ?", (anio_mes,))
            gastos_var = cursor.fetchone()[0]
            cursor.execute("SELECT COALESCE(SUM(monto_mensual), 0) FROM gastos_fijos")
            gastos_fijos = cursor.fetchone()[0]
            gastos_total = gastos_var + gastos_fijos
            
            # 3. Pe.Ya del mes
            cursor.execute("SELECT COALESCE(SUM(total), 0) FROM ventas WHERE strftime('%Y-%m', fecha) = ? AND (LOWER(metodo_pago) = 'pedidosya' OR tipo_origen = 'pedidosya')", (anio_mes,))
            peya = cursor.fetchone()[0]
            
            cursor.execute("INSERT OR REPLACE INTO sociedad (mes, facturacion, gastos, peya) VALUES (?, ?, ?, ?)", (mes_nombre, facturacion, gastos_total, peya))
            conn.commit()
        else:
            mes = request.form.get('mes')
            retiro_eze = float(request.form.get('retiro_eze') or 0)
            retiro_sergio = float(request.form.get('retiro_sergio') or 0)
            cursor.execute("UPDATE sociedad SET retiro_eze = ?, retiro_sergio = ? WHERE mes = ?", (retiro_eze, retiro_sergio, mes))
            conn.commit()
        return redirect(url_for('sociedad'))

    cursor.execute("SELECT id, mes, facturacion, gastos, peya, retiro_eze, retiro_sergio FROM sociedad ORDER BY id")
    datos = cursor.fetchall()
    conn.close()
    
    historial = []
    totales = {'facturacion': 0, 'gastos': 0, 'neto': 0, 'eze_corresponde': 0, 'eze_retiro': 0, 'eze_dif': 0, 'sergio_corresponde': 0, 'sergio_retiro': 0, 'sergio_dif': 0}
    
    for d in datos:
        neto = d[2] - d[3]
        eze_corr = neto * 0.40
        eze_dif = d[5] - eze_corr
        sergio_corr = neto * 0.60
        sergio_dif = d[6] - sergio_corr
        
        historial.append({
            'id': d[0], 'mes': d[1], 'facturacion': d[2], 'gastos': d[3], 'peya': d[4],
            'neto': neto, 'eze_corr': eze_corr, 'eze_retiro': d[5], 'eze_dif': eze_dif,
            'sergio_corr': sergio_corr, 'sergio_retiro': d[6], 'sergio_dif': sergio_dif
        })
        
        totales['facturacion'] += d[2]
        totales['gastos'] += d[3]
        totales['neto'] += neto
        totales['eze_corresponde'] += eze_corr
        totales['eze_retiro'] += d[5]
        totales['eze_dif'] += eze_dif
        totales['sergio_corresponde'] += sergio_corr
        totales['sergio_retiro'] += d[6]
        totales['sergio_dif'] += sergio_dif

    return render_template('sociedad.html', historial=historial, totales=totales)

if __name__ == '__main__':

    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
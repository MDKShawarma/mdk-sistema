"Hola Deepy, soy Sergio de MDK Shawarma. Acá te paso mi archivo PROYECTO.md para que retomes el contexto. [Pegás el texto acá]"

# 🌯 MDK SHAWARMA - Sistema de Gestión
**Última actualización: 09/10/2026**

Sistema completo de gestión para el local: ventas, stock, clientes, pagos online,
puntos de fidelidad, informes y contabilidad. Funciona 24/7 en DonWeb.

 URL: https://sistema.mdk-shawarma.com
🔑 Login dueño: MDK2026

---

## 🏗️ ARQUITECTURA

| Capa | Detalle |
|------|---------|
| Lenguaje | Python + Flask |
| Base de datos | SQLite (mdk.db) - BLINDADA |
| Servidor | VPS DonWeb (149.50.154.101), puerto SSH 5028 |
| Carpeta servidor | /var/www/mdk-sistema |
| Servicio | systemctl restart mdk |
| Carpeta local | C:\Users\w10\Desktop\MDK_Sistema |
| Transporte | GitHub (git push / git pull) |
| HTTPS | Let's Encrypt activo |

---

## 🔄 FLUJO DE TRABAJO DIARIO (CMD + PuTTY)

1. Editar archivos en la compu (Bloc de Notas o el editor que prefieras)
2. En CMD:
   git add .
   git commit -m "descripcion del cambio"
   git push
3. En PuTTY:
   cd /var/www/mdk-sistema
   git pull
   systemctl restart mdk
4. Probar en el navegador

---

## ✅ FUNCIONES QUE YA FUNCIONAN

### Ventas y local
- Pantalla de ventas con carrito, personalización de productos (sin repollo, sin tomate, etc.)
- Descuento automático de stock al vender
- Comanda en 2 copias (COCINA + CLIENTE) con línea de corte
- Impresión desde navegador (window.print) mientras llega la impresora nueva
- Alerta sonora y visual de pedidos QR (verde = pagado, naranja = a cobrar)
- Cierre de caja obligatorio para el empleado a las 22:30

### Pagos online
- Pedidos por QR desde el celular (PWA instalable)
- Pago con MercadoPago integrado y verificado
- Registro automático del pedido al aprobarse el pago
- Etiqueta "PAGADO ONLINE" en el listado de ventas

### Clientes y fidelidad
- 534 clientes cargados (528 recuperados del JSON + nuevos)
- Alta automática de clientes por teléfono (QR y ventas)
- Historial de compras y de puntos por cliente
- Puntos: 1 punto por cada $1.000 pagados
- CANJE DE PUNTOS (instalado 08/10):
  - 100 puntos = $1.000 de descuento
  - Canje en bloques cerrados de 100 puntos
  - Sin mínimo de compra
  - El descuento nunca supera el total de la compra
  - Se registra en el historial como "resta" con el motivo del canje
  - Pendiente: prueba en vivo con una venta real

### Gestión
- Productos con precios editables y orden por importancia
- Stock de ingredientes con mínimos y alertas
- Gastos variables y gastos fijos (con edición)
- Contador: balance del mes, IVA e IIBB estimados, ventas de la semana
- Informe día a día con botón BORRAR DÍA (solo dueño, con confirmación)
- Proveedores con datos de contacto
- Chat con IA local (Ollama)

---

## 🛡️ BLINDAJE DE LA BASE DE DATOS (06/10/2026)

- init_db.py YA NO BORRA la base de datos nunca más
- Si falta una columna nueva, la agrega con ALTER TABLE y conserva todo
- Verificación: grep "os.remove" /var/www/mdk-sistema/init_db.py
  (debe mostrar NADA; si muestra algo, el blindaje se perdió)

---

## 👥 RECUPERACIÓN DE CLIENTES (06/10/2026)

- El 28/09 la base se recreó sola (antes del blindaje) y quedaron 8 clientes
- Se recuperaron 528 clientes desde clientes_importar.json
- Script importar_clientes.py normaliza teléfonos (saca +54, 9, espacios)
  para no duplicar clientes
- Total actual: 534 clientes

---

## 🖨️ IMPRESIÓN - ESTADO ACTUAL

| Etapa | Estado |
|-------|--------|
| RawBT (Android) | ABANDONADO: bloqueado por pantalla de licencia |
| Thermer | ABANDONADO: no detectaba la impresora en la tablet |
| Impresora nueva | XPrinter XP-V320N (LAN, corte automático) - COMPRADA, sin entregar |
| Plan al llegar | Servidor de impresión local en la PC del local; la tablet/envío manda el texto por HTTP y sale impreso con corte automático |
| Mientras tanto | Impresión de comanda desde el navegador (botón IMPRIMIR) |

---

## 🔑 DATOS IMPORTANTES

- SSH: root@149.50.154.101 puerto 5028 (contraseña cambiada el 06/10/2026 desde el panel de DonWeb; está anotada en la agenda de Sergio)
- Panel DonWeb: opción "Software y Accesos" para ver/cambiar la contraseña; NUNCA tocar los botones "Recrear" ni "Vaciar"
- Backup DonWeb: Premium Diario (permite restaurar el servidor completo si hace falta)
- MercadoPago: credenciales en el archivo .env del servidor (no subir a GitHub)
- clients de respaldo: clientes_importar.json (528 clientes, también en GitHub)

---

## 📁 ARCHIVOS CLAVE

| Archivo | Función |
|---------|---------|
| app.py | Todas las rutas del sistema |
| init_db.py | Crea tablas y columnas sin borrar datos (blindado) |
| importar_clientes.py | Recuperación de clientes desde JSON |
| clientes_importar.json | Respaldo de 528 clientes |
| templates/ | Pantallas HTML |
| static/ | Logo, estilos y service-worker (PWA) |

---

## 📌 PENDIENTES (PRÓXIMOS PASOS)

1. 🧪 Probar el canje de puntos con una venta real
2. 🖨️ Configurar la XPrinter XP-V320N cuando llegue (servidor de impresión local)
3. 📱 WhatsApp automático (confirmación de pedidos)
4. 🛵 Integración con PedidosYa
5. 📣 Marketing automático (redes)
6. 💾 Backup diario automático de mdk.db dentro del servidor

---

## 📅 HISTORIAL RESUMIDO

- Ago 2026: sistema base (productos, stock, ventas, gastos, contador, informes)
- Sep 2026: QR + MercadoPago, PWA, HTTPS, alertas, comandas, puntos
- 28/09/2026: incidente de base de datos recreada (se pierden clientes)
- 06/10/2026: blindaje de init_db + recuperación de 528 clientes + contraseña SSH nueva
- 08/10/2026: canje de puntos instalado
- 09/10/2026: botón borrar día en Informe

---

## ACTUALIZACIÓN 21/10/2026

### Impresora instalada
- La XPrinter XP-V320N ya está en el negocio (conectada por USB a la compu)
- Driver instalado en Windows, aparece como "XP-80C" o "XP-80 (copy 1)"

### Puente de impresión (puente_impresion.py)
- Corre en la compu del negocio, escucha en http://192.168.100.175:5001/imprimir
- La tablet le manda el texto de la comanda por HTTP
- El puente la reenvía a la impresora por USB en modo RAW
- Loguea cada impresión y errores

### Autoarranque del puente
- IMPRIMIR_SIEMPRE.bat: loop infinito, si el puente se cae lo reinicia solo
- INICIAR_OCULTO.vbs: lanza el .bat sin mostrar la ventana de CMD
- Los dos son portables (usan %~dp0 y la ruta del script)
- Para dejarlo corriendo: doble clic en INICIAR_OCULTO.vbs

### Fix importante en app.py
- es_empleado() antes usaba request.remote_addr (siempre daba True)
- Ahora usa session.get('rol') == 'empleado' (funciona bien)

### Fix en ventas.html
- Menú condicional: dueño ve 11 items, empleado ve 5 (Ventas, Productos, Stock, Gastos, Cierre de Caja)
- Botón "Volver al Panel" ahora va a "/" (antes iba a /empleado)

### Fix en service-worker.js
- Antes cacheaba "/pedido" y rompía la navegación (al tocar "Menú Empleado" te llevaba a /pedido)
- Ahora: no cachea HTML, solo assets estáticos (/static/)
- CACHE_NAME subió a mdk-pwa-v2 (fuerza la limpieza del caché viejo)
- Estrategia: red primero para navegación, caché solo para assets

### Notas para la próxima sesión
- Probar la tablet con el menú del empleado (debería andar ahora)
- Probar un pedido real desde el QR (ver si imprime automáticamente)
- Si el navegador bloquea HTTPS→HTTP, revisar si hace falta proxy o excepción 
---

## 💡 IDEAS A FUTURO (Investigación)

### 🚁 Delivery con Drones
- **Idea:** Que el cliente pase coordenadas GPS por WhatsApp, el dron salga del techo del negocio y entregue el pedido directo.
- **Estado (Octubre 2026):** No viable en Buenos Aires.
- **Por qué:**
  - Regulación ANAC: El espacio aéreo de CABA es controlado. Prohibido volar sobre multitudes. Solo hay pruebas piloto, no uso comercial masivo.
  - Logística: El GPS del celular falla en edificios altos. Los drones actuales cargan hasta 2.5 kg (un pedido familiar de shawarma pesa más). El viento (Pampero) y los cables/árboles son un riesgo.
  - Operativa: El cliente tendría que ir a un punto abierto y seguro (plaza/estacionamiento) para recibir, no a la puerta de su casa.
- **Alternativas viables a corto plazo:**
  - Pedido con GPS: Agregar un botón en el sistema web para que el cliente capture su ubicación exacta (en vez de escribir la dirección).
  - Cajas térmicas con GPS: Ponerle un AirTag a la caja para que el cliente vea en tiempo real dónde está su moto de reparto.

### 📱 Pedido con GPS
- Implementar en el template `pedido_cliente.html` un botón de "Usar mi ubicación actual" (API de Geolocalización de HTML5) para que el empleado/repartidor vea el mapa exacto sin buscar la dirección a mano.

### 📦 Cajas térmicas con GPS
- Investigar etiquetas GPS (AirTag, Samsung SmartTag, etc.) para las cajas de delivery. Costo estimado: $20.000 ARS. Permite seguimiento en tiempo real desde el sistema.
---

## 🛠️ PLAN PARA LA SEMANA QUE VIENE (PENDIENTE)

### Configurar el puente de impresión en la compu del negocio
- **Problema:** La carpeta del proyecto no está en el Escritorio de la compu del negocio. Hay que crearla y copiar los archivos.
- **Solución segura:** Usar el asistente **Qwen** (que ya está abierto en la compu del negocio) para que nos guíe paso a paso. **No abrir DeepSeek en la compu del negocio** para evitar suspensiones de cuenta.
- **Pasos:**
  1. Crear la carpeta `MDK_Sistema` en el Escritorio de la compu del negocio.
  2. Copiar `puente_impresion.py` (ya está en el negocio, en el Escritorio).
  3. Crear `INICIAR_OCULTO.vbs` e `IMPRIMIR_SIEMPRE.bat` usando Qwen (pedirle que genere el código y guardarlo).
  4. Hacer doble clic en `INICIAR_OCULTO.vbs`.
  5. Probar en el navegador que `http://192.168.100.175:5001` diga "Puente MDK activo".
  6. Hacer una venta de prueba con "Transferencia (MercadoPago)" y ver si imprime el alias `comida.arabe.mp`.

### Prompt para Qwen (copiar y pegar allá):
> "Hola Qwen. Soy Sergio, dueño de MDK Shawarma. Necesito tu ayuda para configurar un puente de impresión local en esta computadora. Te paso los pasos que me dio mi otro asistente para que me guíes paso a paso:
> 1. Crear un archivo `INICIAR_OCULTO.vbs` con el código VBS que te paso.
> 2. Crear un archivo `IMPRIMIR_SIEMPRE.bat` con el código BAT que te paso.
> 3. Ambos archivos deben ir en la carpeta `MDK_Sistema` en el Escritorio.
> 4. Hacer doble clic en `INICIAR_OCULTO.vbs` y probar en el navegador que `http://192.168.100.175:5001` diga 'Puente MDK activo'.
> Por favor, sé muy claro porque no soy técnico." 
---

## 💡 IDEAS PARA DESPUÉS DEL ARRANQUE (Octubre 2026)

### 1. Botón "Hacer Pedido" en la web (COMPLETADO)
- Se agregó el botón en el menú de la web pública de DonWeb.
- Apunta a `https://sistema.mdk-shawarma.com/pedido`.

### 2. Pedido Programado (Para más tarde)
- **Cómo funciona:** En la pantalla de pedido por QR, si el cliente elige MercadoPago, se le muestra un campo opcional para elegir la hora de retiro.
- **Advertencia:** Debe llevar un cartel que diga: *"⚠️ IMPORTANTE: El horario solicitado es una preferencia, no una garantía. Si hay mucha demanda en ese momento, tu pedido puede demorar unos minutos más."*
- **Validación:** Solo se confirma el pedido cuando el pago de MercadoPago está aprobado.

### 3. Cálculo de Demora Automático (Inteligencia de Cola)
- **Cómo funciona:** El sistema calcula el tiempo estimado de espera basándose en:
  1. Cantidad de pedidos en cola en ese momento.
  2. Tiempo estándar de preparación por producto (dato que dará el empleado que corta y arma los shawarmas).
  3. Capacidad de la cocina.
- **Qué ve el cliente:** Al confirmar el pedido, aparece un cartel con el tiempo estimado (ej: "⏳ Demora estimada: 20 minutos").
- **Pendiente:** Preguntar al empleado cuánto tarda en armar un shawarma (en minutos) para configurar la base del cálculo.

### 4. Mapa de Calor de Delivery
- Guardar el barrio/dirección que escribe el cliente en los pedidos.
- Mostrar un gráfico de los barrios con más pedidos para optimizar zonas de delivery.

### 5. Pedido con GPS y Cajas Térmicas con GPS
- (Ya anotado en la sección de ideas a futuro).

---

## ACTUALIZACIÓN 26/10/2026

### Cálculo de demora automático (IMPLEMENTADO)
- El sistema calcula la demora estimada en base a los pedidos en cola.
- Fórmula actual: 1 pedido en cola = 7 minutos.
- Se muestra al cliente en la pantalla de confirmación: "⏳ Demora estimada: ~X minutos".
- Funciona en `/nuevo_pedido` (pedidos por QR).

### Mejora pendiente para el cálculo de demora
- **Problema:** El cálculo actual no tiene en cuenta los productos del carrito (ej: papas fritas tardan más).
- **Solución propuesta:** Sumar los tiempos de preparación de cada producto en lugar de usar un tiempo fijo por pedido.
- **Tiempos acordados con Sergio:**
  - Shawarma / Falafel / Fatay / Kebbe: 7 minutos.
  - Papas fritas / Nuggets: 6 minutos.
  - Bebidas: 0 minutos.
  - Postres: 1 minuto.
- **Ejemplo:** 1 shawarma + 1 papas = 13 minutos de demora.
- **Estado:** Pendiente de programar.

---

## ACTUALIZACIÓN 27/10/2026

### Impresión térmica (XPrinter XP-V320N)
- El ticket se imprime con el puente local (`puente_impresion.py`).
- **Letra grande:** Se implementó el modo "Doble Alto y Doble Ancho" de ESC/POS para que los clientes mayores lean fácilmente.
- **Corte automático:** Funciona perfecto. Separa la comanda de COCINA de la de CLIENTE.
- **Ancho del ticket:** Se ajustó a 24 caracteres por línea (por la letra doble) para que no se corte nada.

### Fix en guardado de notas (Personalizaciones)
- **Problema:** Las opciones ("Sin repollo", "Sin tomate", etc.) no se guardaban ni se imprimían en las ventas del local.
- **Solución:** Se modificó `app.py` (función `ventas`) para que tome `item['notas']` del carrito. Ahora las notas se guardan en la base de datos y salen en el ticket.

### Redes y conexión (IMPORTANTE)
- La compu del negocio ahora está en la red `home` (IP: `192.168.0.192`).
- Cuando vaya al negocio, la red es `Shawarma` (IP esperada: `192.168.100.175`).
- **El `ventas.html` sigue apuntando a `192.168.100.175`**. Cuando esté en el negocio, va a funcionar directo.
- **Para probar en casa:** Si se necesita probar desde la red `home`, hay que cambiar la IP en el código a `192.168.0.192` (y acordarse de volverla a cambiar al ir al negocio).

---

## ACTUALIZACIÓN 28/10/2026

### ¡IMPRESORA FUNCIONANDO AL 100% EN EL NEGOCIO! 🎉
- El ticket ahora sale perfecto: letra grande, legible y con las notas (ej: "Sin repollo") bien visibles.
- El corte automático funciona (separa la comanda de COCINA de la de CLIENTE).
- Se eliminó el botón de "imprimir pantalla" (window.print) para que nunca más salga el ticket feo con los botones del sistema.

### El gran problema de hoy: El nombre de la impresora
- Windows creó varias copias de la impresora con nombres raros (XP-80, XP-80 copy 1, etc.).
- El puente de Python estaba buscando "XP-80C", pero el nombre real que funcionaba era **"MDK Ticket"**.
- **Solución:** Se cambió el archivo `puente_impresion.py` para que busque `NOMBRE_IMPRESORA = "MDK Ticket"`.
- ⚠️ **IMPORTANTE PARA EL FUTURO:** Si alguien toca las impresoras en Windows y le cambia el nombre, el puente va a dejar de funcionar. El nombre debe ser siempre `"MDK Ticket"`.

### Estado actual del sistema
- Red del negocio: `Shawarma` (IP de la compu: `192.168.100.175`).
- Puente corriendo en la compu del negocio (ventana negra abierta).
- Sistema web apuntando a la IP correcta.
- **TODO LISTO PARA EMPEZAR A TRABAJAR DE VERDAD.**

---

## ACTUALIZACIÓN 28/10/2026 (CIERRE DE CAJA Y PEDIDOS QR)

### Cierre de Caja simplificado
- **Se quitó el horario límite de las 22:30:** Ahora la empleada puede hacer el cierre cuando terminen, sin apuros.
- **Campo de MercadoPago oculto:** La empleada ya no tiene que anotar lo que hay en MercadoPago. Solo anota el efectivo contado y el sistema hace el resto automáticamente.
- **Menú de empleado:** Se verificó que al entrar como empleado (sin contraseña), la pantalla solo muestra su menú y el formulario simplificado de cierre.

### Fix crítico en `app.py` (Pedidos por QR)
- **Problema:** En la función `nuevo_pedido`, el `conn.commit()` (que guarda los datos) estaba dentro de un bloque `if` de los puntos. Si un cliente pedía y no sumaba puntos, el pedido no se guardaba en la base de datos (aunque al cliente le aparecía confirmado).
- **Solución:** Se movió el `conn.commit()` afuera de esa condición para que **todos** los pedidos se guarden siempre.
- **Fix de indentación:** Se corrigió un error de espacios en la función `cierre_caja` que impedía que el sistema levante correctamente.

---

## ACTUALIZACIÓN 29/10/2026

### Inicio automático del puente (Compu del negocio)
- Se creó el archivo `IMPRIMIR_SIEMPRE.bat` en el Escritorio del negocio.
- Se creó el archivo `INICIAR_OCULTO.vbs` para que el empleado no tenga que usar CMD.
- El empleado solo hace doble clic en `INICIAR_OCULTO.vbs` y el puente arranca invisible en segundo plano.
- El archivo `puente_impresion.py` se dejó en el Escritorio junto a estos dos archivos.

### Arreglos en la pantalla de Ventas (`ventas.html`)
- **Botón Volver al Panel:** Ahora el botón tiene lógica condicional. Si es dueño, va al Panel Principal (`/`). Si es empleado, va directo a su Panel (`/empleado`).
- **Menú de empleado:** Se agregó el botón "👨‍🍳 Menú Empleado" en la barra de navegación superior para que la empleada pueda volver rápido a su panel de opciones.

### Permisos y Seguridad (Confirmado)
- **Modificación de productos:** Queda restringido únicamente al dueño (con contraseña). Los empleados solo pueden ver la lista de productos y precios, pero no modificarlos ni agregar nuevos. Esto evita errores humanos o fraudes.

---

## ACTUALIZACIÓN 29/10/2026 (MÓDULO DE MARKETING IA)

### Nuevo: Departamento de Marketing IA
- Se creó la pantalla `/marketing` en el sistema (visible en el menú superior solo para el dueño).
- **Función:** La IA analiza cuál fue el producto más vendido del día y redacta un posteo atractivo para Instagram con emojis, llamado a la acción (WhatsApp) y hashtags.
- **Botón:** "📋 Copiar Texto" para pegarlo directo en la app de Instagram.

### Tecnología utilizada (Groq)
- Se descartó usar Ollama local (el servidor DonWeb no tiene recursos suficientes).
- Se conectó con la API de **Groq** (IA en la nube, ultrarrápida y gratuita).
- Modelo utilizado: `openai/gpt-oss-20b`.
- **Seguridad:** La clave de Groq (`GROQ_API_KEY`) se guarda en el archivo `.env` del servidor, NUNCA en el código de GitHub.

### Fix aplicado para el error 403 (Forbidden)
- **Problema:** Groq bloqueaba la petición porque el modelo anterior fue retirado y el sistema no enviaba los headers de seguridad.
- **Solución:** Se actualizó el modelo a `openai/gpt-oss-20b` y se agregaron headers (`User-Agent`, `Accept`, `Accept-Language`) para simular un navegador real y evitar el bloqueo.

### Nota para el futuro
- El módulo está diseñado para escalar. Próximos pasos posibles:
  - Generar posteos para WhatsApp.
  - Generar promociones basadas en el stock bajo.
  - Generar imágenes (requiere API externa o instalar Stable Diffusion).

---

## ACTUALIZACIÓN 30/10/2026 (INTEGRACIÓN PEDIDOSYA)

### Aumento automático en PedidosYa
- Se implementó la lógica para que los precios de PedidosYa (que tienen un 27.85% de aumento respecto al mostrador) se apliquen automáticamente.
- **En la pantalla (`ventas.html`):** Cuando el empleado toca el botón "🛵 PEDIDOSYA", todos los precios de los productos cambian al instante en la pantalla. Si vuelve a "MOSTRADOR", vuelven a la normalidad.
- **En el servidor (`app.py`):** El sistema calcula el total multiplicando el precio base por 1.2785 cuando el origen es `pedidosya`, tanto para el ticket como para la base de datos.
- **Aclaración:** Los pedidos de PedidosYa no suman al cierre de caja físico (se cobran por la app), pero sí quedan registrados en el informe para calcular la comisión y las ganancias reales.

### Nuevo módulo de Marketing IA
- (Ya documentado en la actualización anterior, pero ahora está linkeado en el menú superior para dueños).

---

## ACTUALIZACIÓN 30/10/2026 (SESIÓN TARDE)

### ✅ Lo que se hizo
- **Botón "📣 Marketing IA" agregado a todas las pantallas del menú dueño** (11 archivos modificados con script Python `agregar_marketing.py`).
- **Hora del ticket corregida:** timezone del servidor cambiada a `America/Argentina/Buenos_Aires` (`timedatectl set-timezone`). Antes mostraba UTC (3 hs menos).
- **`.env` protegido:** se agregó a `.gitignore` y se sacó del tracking (`git rm --cached .env`). Ya no se sube por error.

### ⚠️ Incidentes y resolución
- **`app.py` se cortó** al pegarse completo desde el chat → borró 313 líneas → sitio caído (error 500).
- **Restaurado en la compu** con `git reset --hard HEAD~1` + `git push -f` → volvió a `6a4089e`.
- **El servidor quedó en el commit roto (`d219b43`)** → error 500 al entrar a `/`.
- **Restaurado en el servidor** con `git checkout 6a4089e -- app.py` + `systemctl restart mdk` → sitio online (302 a `/pedido`).

### 📌 Pendientes para la próxima
1. **Nombre del cliente en el ticket impreso:** aparece en la comanda en pantalla (bloque cliente) pero NO en el bloque cocina. Falta unificar.
2. **Alinear `main` del servidor con `origin/main`:** el servidor está 1 commit adelante (`d219b43` roto). Hacer `git reset --hard 6a4089e` en el servidor.
3. **Verificar impresión física** del ticket con nombre + hora correcta (cuando Sergio esté en el negocio).

### 🛑 Reglas aprendidas
- ❌ **Nunca pegar `app.py` completo desde el chat** → se corta y rompe el sistema. Editar línea por línea con `Ctrl+F`.
- ❌ **Nunca `git add .`** → siempre `git add archivo_especifico`.
- ✅ Antes de tocar el servidor: `git --no-pager status` y `git --no-pager log --oneline -3`.
- ✅ Si `git status` abre el visor `less`, usar `git --no-pager status` o apretar `q` para salir.

---

## ACTUALIZACIÓN 02/11/2026 (NOMBRE EN TICKET + FIX RECETAS)

### ✅ Lo que se hizo
- **Nombre del cliente en los 2 tickets** (COCINA y CLIENTE):
  - En `app.py`: se agregó `nombre_cliente` antes del `conn.commit()` de la función `ventas()`, y se incluyó `'cliente': nombre_cliente` en el diccionario `comanda`.
  - En `ventas.html`: se agregó el bloque `{% if comanda.cliente and comanda.cliente != 'Sin cliente' %}` en los dos bloques de comanda (cocina y cliente), justo debajo del número de pedido.
  - **Resultado:** los dos tickets muestran el nombre correctamente. ✅

### ⚠️ Incidente: error 500 al confirmar venta
- **Causa:** la tabla `recetas` no existía en `mdk.db` del servidor (`sqlite3.OperationalError: no such table: recetas`).
- **Motivo:** `init_db.py` nunca definió `CREATE TABLE recetas`, y en algún momento se perdió del `mdk.db`.
- **Solución:** se creó la tabla `recetas` manualmente con Python desde PuTTY (script de una línea). Confirmado con `SELECT name FROM sqlite_master`.
- **Importante:** la tabla quedó **vacía** (sin ingredientes cargados). Las ventas funcionan porque el código tiene un `else` que descuenta stock del producto directo. **Pendiente:** cargar las recetas reales.

### 📌 Pendientes
1. **Cargar la tabla `recetas`** con los ingredientes reales de cada producto (para que descuente stock de ingredientes automáticamente al vender).
2. **Agregar `CREATE TABLE recetas` a `init_db.py`** para que no vuelva a perderse en el futuro.
3. **Probar impresión física** en el negocio con nombre + hora correcta.
4. **Verificar el estado del servidor** con `git --no-pager status` (debería estar limpio, sin commits locales adelante).

### 🛑 Reglas (siguen vigentes, actualizadas)
- ❌ **Nunca pegar `app.py` completo desde el chat** → se corta y rompe el sistema. Editar línea por línea con `Ctrl+F`.
- ❌ **Nunca `git add .`** → siempre `git add archivo_especifico`.
- ✅ Antes de tocar el servidor: `git --no-pager status` y `git --no-pager log --oneline -3`.
- ✅ Si `git status` abre el visor `less`, usar `git --no-pager status` o apretar `q` para salir.
- ✅ **Antes de modificar `app.py`**, verificar sintaxis con: `python -c "import ast; ast.parse(open('app.py', encoding='utf-8').read()); print('SINTAXIS OK')"`.

---

## ACTUALIZACIÓN 03/11/2026 y 04/11/2026 (STOCK DE BEBIDAS + CAÍDA DONWEB)

### ✅ 03/11/2026 - Carga de stock de bebidas
- **Se cargaron 47 productos de bebidas** (gaseosas, jugos, cervezas, vinos, aperitivos) con stock real.
- **Se eliminaron 14 productos viejos duplicados** (GASEOSA - Coca Cola, AGUA - Con gas, CERVEZA - Andes IPA, etc.).
- **Los nombres definitivos son:** COCA COLA, COCA 0, Sprite, Sprite Zero, Fanta, Agua, Soda, Jugo Naranja/Frutilla, Jugo Banana/Anana Frutilla, Jugo Manzana, Jugo Pomelo, Grolsch Rubia/IPA, Andes IPA/Roja/Negra/Rubia, Quilmes Cero/Stout, Heineken Cero/Rubia, Baileys, Fernet Lata, Gin Tonic, Gancia Lata, Rosé, Anís Botella, Vino Amalaya, Vino Barrel, Vino Nina, Vino Dadá Rosé (Lata), Lata Dada, etc.

### ⚠️ 03/11/2026 - Caída del nodo OS4 de DonWeb
- **DonWeb tuvo una incidencia en el nodo OS4** (donde está alojado el servidor) que dejó el sistema inaccesible por varias horas.
- **El panel de DonWeb también estaba caído** ("cluster no disponible"), no se podía reiniciar ni tocar el firewall.
- **Se abrió un ticket en DonWeb** y confirmaron que el servicio se estaba restableciendo.
- **Los datos quedaron intactos** (verificado con `SELECT COUNT(*) FROM productos WHERE categoria LIKE '%Bebida%'` → 47).

### ✅ 04/11/2026 - Carga de stock de comidas/postres
- **Bolsa panes:** 32 unidades
- **KEBBE:** 22 unidades
- **Deditos Nuez:** 16 unidades (nuevo)
- **Deditos Pistacho:** 14 unidades (nuevo)
- **Eliminados:** DEDITOS (genérico) y Pan individual (no se usaban).

### 📌 Pendientes
1. **Cargar las recetas** (Sergio las pasa por escrito y se cargan con un comando).
2. **Cargar más stock de comidas/postres** (shawarma, falafel, etc.).
3. **Verificar la impresora** en el negocio (cuando Sergio esté allí).
4. **Actualizar el `PROYECTO.md`** con lo de hoy (esto mismo).

### 🛑 Reglas (siguen vigentes)
- ❌ **Nunca pegar `app.py` completo desde el chat** → se corta y rompe el sistema. Editar línea por línea con `Ctrl+F`.
- ❌ **Nunca `git add .`** → siempre `git add archivo_especifico`.
- ✅ Antes de tocar el servidor: `git --no-pager status` y `git --no-pager log --oneline -3`.
- ✅ Si `git status` abre el visor `less`, usar `git --no-pager status` o apretar `q` para salir.
- ✅ **Antes de modificar `app.py`**, verificar sintaxis con: `python -c "import ast; ast.parse(open('app.py', encoding='utf-8').read()); print('SINTAXIS OK')"`.
- ✅ **Para cargar stock o datos masivos**, usar scripts de Python en PuTTY (no editar la base a mano).

---

## ACTUALIZACIÓN 04/11/2026 (RECETAS + PRECIOS + LIMPIEZA)

### ✅ Recetas cargadas (escandallo)
- **Shawarma:** Pan pita (1 u), Bola de lomo (0.2 kg), Repollo (0.08 kg), Tomate (0.06 kg), Cebolla (0.06 kg)
- **Falafel:** Pan pita (1 u), Croquetas de garbanzo (4 u), Repollo (0.08 kg), Tomate (0.06 kg), Cebolla (0.06 kg)
- **Humus:** Garbanzos (0.2 kg), Limón (0.06 kg), Ajo en polvo (0.002 kg), Sal (0.002 kg), Garam masala (0.00015 kg), Aceite de oliva (0.01 L), Agua (0.01 L)
- **Papas fritas (combo):** Papas (0.2 kg)
- **Papas fritas (individual):** Papas (0.4 kg)

### ✅ Precios cargados (todos los productos)
- **Bebidas:** Agua $3500, COCA COLA $4000, COCA 0 $4000, Sprite $4000, Sprite Zero $4000, Fanta $4000, Soda $3500, Jugos $4500
- **Cervezas:** todas $5000 (Grolsch, Andes, Quilmes, Heineken, Imperial, Patagonia, Michelob, Stella, Corona, Amstel, Artesanal Pampa, Salta Cautiva)
- **Aperitivos y vinos:** Baileys $6500, Fernet Lata $5000, Gin Tonic $6000, Spritz $6000, Gancia Lata $5000, Rosé $6000, Anís Botella $2000, Vino Amalaya $8000, Vino Barrel $16000, Vino Nina $8000, Vino Dadá Rosé (Lata) $6000, Lata Dada $6000
- **Postres:** Deditos Nuez $2000, Deditos Pistacho $2000
- **Papas:** combo $8000, individual $8000

### ✅ Stock de comidas (configuración)
- **Shawarma y Falafel:** stock 9999 (no controlan stock propio, se descuenta por ingredientes)
- **Resto de comidas:** stock 0 (se carga manualmente por unidad/pote)
- **Bolsa panes:** 32
- **KEBBE:** 22 (se cargó pero quedó en 0, Sergio lo carga manualmente)
- **Deditos Nuez:** 16
- **Deditos Pistacho:** 14

### ✅ Limpieza de ingredientes
- **Eliminados 14 ingredientes viejos** que no se usaban en recetas: Carne picada, Harina, Aceite freidora, Aceite cocina, Vinagre, Comino, Aji molido, Chimichurri, Queso crema, Pasta de mani, Morron, Papas congeladas, Kebbes, Postres.
- **Eliminado duplicado:** `Limon` (sin tilde) — quedó solo `Limón`.
- **Ingredientes actuales:** 15 (Pan pita, Bola de lomo, Repollo, Tomate, Cebolla, Garbanzos, Limón, Ajo en polvo, Sal, Garam masala, Aceite de oliva, Perejil, Papas, Croquetas de garbanzo, Agua).

### ✅ Prueba de descuento automático
- Se vendió 1 shawarma de prueba y **los 5 ingredientes se descontaron correctamente** (Bola de lomo -0.2 kg, Pan pita -1 u, Cebolla -0.06 kg, Repollo -0.08 kg, Tomate -0.06 kg).

### 📌 Pendientes
1. **Cargar stock real de ingredientes** (carne, pan, verduras, etc.) cuando Sergio esté en el negocio.
2. **Cargar stock de comidas** (Humus, Fatay, Kebbe, combos, etc.) manualmente desde Productos.
3. **Cargar receta de Fatay** (Sergio la pasa por escrito).
4. **Probar la impresora** en el negocio.
5. **Verificar que el descuento de ingredientes funcione** con ventas reales.

### 🛑 Reglas (siguen vigentes)
- ❌ **Nunca pegar `app.py` completo desde el chat** → se corta y rompe el sistema. Editar línea por línea con `Ctrl+F`.
- ❌ **Nunca `git add .`** → siempre `git add archivo_especifico`.
- ✅ Antes de tocar el servidor: `git --no-pager status` y `git --no-pager log --oneline -3`.
- ✅ Si `git status` abre el visor `less`, usar `git --no-pager status` o apretar `q` para salir.
- ✅ **Antes de modificar `app.py`**, verificar sintaxis con: `python -c "import ast; ast.parse(open('app.py', encoding='utf-8').read()); print('SINTAXIS OK')"`.
- ✅ **Para cargar stockG o datos masivos**, usar scripts de Python en PuTTY (no editar la base a mano).
- ✅ **Para scripts largos en PuTTY**, usar `cat > /tmp/script.py << 'EOF' ... EOF` y después `python3 /tmp/script.py` (evita errores de pegado).

---

## ACTUALIZACIÓN 06/11/2026 (MIGRACIÓN A RACKNERD)

### ✅ Migración completada (servidor nuevo)
- **Servidor nuevo:** RackNerd (2 GB RAM, 2 vCPU, 35 GB SSD, Ubuntu 24.04).
- **IP nueva:** `198.44.125.27`
- **SSH:** puerto 22, usuario `root`
- **Panel de control:** https://ctrl.racknerd.com (usuario: `vmuser382085`)
- **Costo:** $35.99 USD/año (precio de renovación se mantiene).
- **Motivo:** DonWeb tuvo múltiples caídas del nodo OS4 que dejaron el sistema inaccesible por horas/días.

### ✅ Pasos realizados en el servidor nuevo
1. Instalación de Python 3, Nginx, Git, SQLite, Certbot.
2. Clonado del proyecto desde GitHub (`/var/www/mdk-sistema`).
3. Copia de la base de datos (`mdk.db`, 104 KB) desde DonWeb.
4. Entorno virtual + dependencias (Flask, gunicorn, mercadopago, python-dotenv).
5. Archivo `.env` con las claves (MercadoPago + Groq).
6. Servicio `mdk` en systemd (`/etc/systemd/system/mdk.service`).
7. Nginx como proxy inverso (puerto 80 → 5000).
8. Certificado SSL con Let's Encrypt (Certbot).
9. DNS cambiado en DonWeb: registro A de `sistema.mdk-shawarma.com` → `198.44.125.27`.
10. Propagación DNS global verificada en whatsmydns.net.

### ✅ Estado actual (06/11/2026)
- **Sitio:** https://sistema.mdk-shawarma.com funciona al 100% en RackNerd.
- **SSL:** Certificado válido hasta 03/02/2027 (renovación automática configurada).
- **Sistema:** `active (running)` en el servidor nuevo.
- **Base de datos:** intacta (productos, precios, recetas, stock).

### 📌 Pendientes
1. **Probar el sistema completo** desde el navegador (ventas, stock, recetas).
2. **Probar la impresora** en el negocio (el puente sigue funcionando, pero ahora le pega al servidor nuevo).
3. **Decidir qué hacer con DonWeb:**
   - Dar de baja solo el VPS (mantener el hosting web si se usa).
   - O migrar la web de negocio a RackNerd.
   - O transferir el dominio a otro registrador.
4. **Actualizar el `PROYECTO.md`** con lo de hoy (esto mismo).
5. **Backup automático** de `mdk.db` en el servidor nuevo (pendiente de configurar).

### 🛑 Reglas (siguen vigentes)
- ❌ **Nunca pegar `app.py` completo desde el chat** → se corta y rompe el sistema. Editar línea por línea con `Ctrl+F`.
- ❌ **Nunca `git add .`** → siempre `git add archivo_especifico`.
- ✅ Antes de tocar el servidor: `git --no-pager status` y `git --no-pager log --oneline -3`.
- ✅ Si `git status` abre el visor `less`, usar `git --no-pager status` o apretar `q` para salir.
- ✅ **Antes de modificar `app.py`**, verificar sintaxis con: `python -c "import ast; ast.parse(open('app.py', encoding='utf-8').read()); print('SINTAXIS OK')"`.
- ✅ **Para cargar stock o datos masivos**, usar scripts de Python en PuTTY (no editar la base a mano).
- ✅ **Para scripts largos en PuTTY**, usar `cat > /tmp/script.py << 'EOF' ... EOF` y después `python3 /tmp/script.py` (evita errores de pegado).
- ✅ **Servidor nuevo:** RackNerd `198.44.125.27` (puerto 22, root).
- ✅ **Servidor viejo (DonWeb):** `149.50.154.101` (puerto 5028, root) — pendiente de baja.

---

## ACTUALIZACIÓN 06/11/2026 (PRECIOS PEDIDOSYA DIFERENCIADOS)

### ✅ Problema detectado
- Los precios de **PedidosYa** son distintos a los del **mostrador** (por la comisión de la plataforma).
- Antes el sistema **calculaba** el precio de PedidosYa con `precio × 1.2785`, pero no coincidía exacto con los precios reales de PedidosYa ($18.000 vs $17.899).
- **Riesgo:** la caja diaria daba diferencias de $100-$300 por pedido.

### ✅ Solución implementada
- **Columna nueva `precio_pedidosya`** en la tabla `productos`.
- **Precios de PedidosYa cargados** (23 productos):
  - shawarma $18.000, FALAFEL $14.500, HUMUS $9.000, PAPAS FRITAS $9.000, FATAY $5.000, KEBBE $13.500
  - Agua $5.000, COCA COLA $5.000, COCA 0 $5.000, Sprite $5.000, Sprite Zero $5.000, Fanta $5.000, Soda $5.000
  - Deditos Nuez $3.000, Deditos Pistacho $3.000
  - Combo shawarma + papas $24.500, Combo kebbe + papas $19.500, Combo falafel + papas $19.500, Combo fatay + papas $11.000, 4 fatay + papas $27.000, Combo humus + papas $14.000
  - Baklava royal (2) + baileys $12.000, 2 baklava pistacho + baileys $12.000
- **`app.py`:** el cálculo de PedidosYa ahora usa `producto[2] if producto[2] > 0 else round(producto[1] * 1.2785, 2)` (si hay precio PedidosYa cargado, lo usa; si no, calcula con el 27.85%).
- **`ventas.html`:** se reemplazó `MULT_PEDIDOSYA = 1.2785` por un objeto `PRECIOS_PEDIDOSYA` con los precios fijos. El JS usa ese objeto en la vista previa.
- **`productos.html`:** ahora muestra **2 campos editables** por producto:
  - Precio mostrador (el original)
  - Precio PedidosYa (borde naranja, nuevo)
  - Se guardan juntos con el botón 💾.

### ✅ Resultado
- En la pantalla de Ventas, al tocar **🏪 MOSTRADOR** → shawarma $14.000.
- Al tocar **🛵 PEDIDOSYA** → shawarma $18.000 (exacto, no $17.899).
- Ambos precios editables desde **📦 Productos**.

### 📌 Pendientes
1. **Probar una venta completa** por mostrador y por PedidosYa (confirmar que la caja da bien).
2. **Productos sin precio PedidosYa** (cervezas, vinos, aperitivos, jugos, algunos combos viejos) → siguen calculando con 27.85%. Se venden solo en el local, no por PedidosYa.
3. **Configurar backup automático** de `mdk.db` en RackNerd (pendiente).
4. **Decidir qué hacer con DonWeb** (baja del VPS, migrar la web de negocio, o transferir dominio).

### 🛑 Reglas nuevas (aprendidas hoy)
- ✅ **NUNCA pisar los precios del mostrador con los de PedidosYa.** Son dos listas separadas.
- ✅ **Los precios del mostrador** van en la columna `precio`.
- ✅ **Los precios de PedidosYa** van en la columna `precio_pedidosya`.
- ✅ **Cuando se cambia un precio de PedidosYa**, hacerlo desde **📦 Productos** (campo naranja).
- ✅ **Si un producto no tiene precio de PedidosYa cargado**, el sistema calcula con 27.85% (fallback).

### 🛑 Reglas (siguen vigentes)
- ❌ **Nunca pegar `app.py` completo desde el chat** → se corta y rompe el sistema. Editar línea por línea con `Ctrl+F`.
- ❌ **Nunca `git add .`** → siempre `git add archivo_especifico`.
- ✅ Antes de tocar el servidor: `git --no-pager status` y `git --no-pager log --oneline -3`.
- ✅ Si `git status` abre el visor `less`, usar `git --no-pager status` o apretar `q` para salir.
- ✅ **Antes de modificar `app.py`**, verificar sintaxis con: `python -c "import ast; ast.parse(open('app.py', encoding='utf-8').read()); print('SINTAXIS OK')"`.
- ✅ **Para cargar stock o datos masivos**, usar scripts de Python en PuTTY (no editar la base a mano).
- ✅ **Para scripts largos en PuTTY**, usar `cat > /tmp/script.py << 'EOF' ... EOF` y después `python3 /tmp/script.py`.
- ✅ **Servidor nuevo:** RackNerd `198.44.125.27` (puerto 22, root).
- ✅ **Servidor viejo (DonWeb):** `149.50.154.101` (puerto 5028, root) — pendiente de baja.

---

## 🚨 ALERTA CRÍTICA: MIGRACIÓN DE DONWEB A RACKNERD (PENDIENTE)

**El sistema YA está en RackNerd, pero DonWeb sigue cobrando y teniendo el control de:**
1. **Dominio `mdk-shawarma.com`:** Hay que transferirlo o cambiar los Nameservers a RackNerd (o a Cloudflare para mejor gestión).
2. **Correo electrónico:** Si se usa el correo con el dominio, hay que migrarlo antes de dar de baja DonWeb.
3. **Página web del negocio:** Si está alojada en DonWeb, hay que mover los archivos al servidor nuevo (RackNerd) o a otro hosting.
4. **VPS viejo (`149.50.154.101`):** Dar de baja el servicio para que no sigan facturando.
5. **Ticket de reclamo:** Se abrió un ticket por el mal servicio, ver si hay respuesta o crédito a favor.

**Estado actual del dominio:**
- Registrador: DonWeb.
- DNS: Apunta a RackNerd (`198.44.125.27`) para el subdominio `sistema`.
- Pendiente: Decidir si se transfiere el dominio completo a Namecheap/Cloudflare o se queda en DonWeb solo como registrador.

---

## ACTUALIZACIÓN 12/11/2026 (CLOUDFLARE + ORDEN DE VENTAS)

### ✅ Migración del DNS a Cloudflare
- **Nameservers cambiados en DonWeb** a los de Cloudflare (`rene.ns.cloudflare.com` y `saanvi.ns.cloudflare.com`).
- **Cloudflare está activo** y protegiendo el dominio `mdk-shawarma.com`.
- **Registro `sistema`** apuntando a RackNerd (`198.44.125.27`) con proxy en "Solo DNS".
- **Registros de correo** (MX, TXT, DKIM) preservados y en "Solo DNS".
- **DNSSEC:** desactivado por defecto en DonWeb, sin riesgos.
- **El dominio sigue registrado en DonWeb** hasta abril de 2027 (no se pagó transferencia, solo se cambió el DNS).

### ✅ Cambios en la pantalla de Ventas (para el empleado)
- **Cervezas unificadas:** se ocultaron las marcas específicas (Andes, Corona, etc.) y se crearon 4 productos genéricos a $5000: **Cerveza Rubia, Cerveza IPA, Cerveza Roja, Cerveza Negra**.
- **Cervezas sin alcohol:** se mantienen individuales (Quilmes Cero, Heineken Cero).
- **Orden por grupos:** los productos se agrupan en COMIDA, GASEOSAS, JUGOS, CERVEZAS, POSTRES, VINOS, VARIOS.
- **Prioridad en COMIDA:** shawarma → FALAFEL → FATAY → HUMUS → KEBBE → PAPAS FRITAS → resto → combos → pan/X mayor/adicional.
- **"Adicional de pan"** creado a $600 (al final de COMIDA).
- **"X mayor" inteligente:** al tocar X mayor, se abre un menú para elegir el producto real, la cantidad y el precio total mayorista. El sistema descuenta el stock del producto elegido y deja la nota "Venta por Mayor".

### ✅ Carga de stock real (12/11/2026)
- **Bebidas:** Agua 9, Soda 6, COCA COLA 18, COCA 0 8, Sprite 0, Sprite Zero 6, Fanta 3, Jugos (5, 9, 6, 1).
- **Cervezas:** Rubia 4, IPA 0, Roja 3, Negra 7, Quilmes Cero 4, Heineken Cero 2.
- **Comidas:** FATAY 34, KEBBE 20, Bolsa panes 32, Deditos Nuez 14, Deditos Pistacho 13.
- **Ingredientes:** Carne (Bola de lomo) 6 kg, Limón 2 kg, Repollo 1 kg, Queso crema 12 kg, Aceite de freidora 20 L, Aceite de oliva 1 L, Ajo en polvo 0.5 kg, Perejil 0.1 kg.
- **Tomate y Cebolla:** en 0 (Sergio los carga cuando sepa cuánto es "medio cajón").
- **Harina y Vinagre:** en 0 (no hay).

### 📌 Pendientes
1. **Configurar el correo gratis en Cloudflare** (para que los mails `@mdk-shawarma.com` lleguen a Gmail).
2. **Dar de baja el VPS viejo de DonWeb** (`149.50.154.101`) para que no sigan cobrando.
3. **Ver si DonWeb respondió al ticket** de reclamo por el mal servicio.
4. **Integración con PedidosYa** (esperando que envíen las credenciales por mail).

### 🛑 Reglas (siguen vigentes)
- ❌ **Nunca pegar `app.py` completo desde el chat** → se corta y rompe el sistema.
- ❌ **Nunca `git add .`** → siempre `git add archivo_especifico`.
- ✅ Verificar sintaxis antes de reiniciar: `python3 -c "import ast; ast.parse(open('app.py', encoding='utf-8').read()); print('SINTAXIS OK')"`.
- ✅ **Servidor nuevo:** RackNerd `198.44.125.27` (puerto 22, root).
- ✅ **Servidor viejo (DonWeb):** `149.50.154.101` (puerto 5028) — pendiente de baja.
- ✅ **DNS:** Cloudflare (`rene.ns.cloudflare.com` / `saanvi.ns.cloudflare.com`).

---

## ACTUALIZACIÓN 12/11/2026 (TARDE - SIMPLIFICACIÓN DE CERVEZAS Y PEDIDOS)

### ✅ Simplificación de Cervezas (definitiva)
- Se **eliminaron todas las marcas específicas** de cervezas de la base de datos (Amstel, Andes, Corona, Grolsch, Heineken, Imperial, Michelob, Patagonia, Quilmes, Salta Cautiva, Stella).
- También se eliminaron los productos genéricos viejos que estaban en "Oculto".
- **Stock sumado:** Las cervezas que tenían stock (Quilmes Cero 4, Heineken Cero 2, Michelob 1) se sumaron al stock de **Cerveza Rubia**.
- **Stock final de cervezas:**
  - Cerveza Rubia: 47
  - Cerveza IPA: 18
  - Cerveza Roja: 21
  - Cerveza Negra: 7
- **Botón "Reponer":** Se agregó el botón a las 4 cervezas nuevas (por categoría y por nombre).

### ✅ Orden de la pantalla de Pedidos (`/pedido`)
- Se modificó `app.py` para que la ruta `/pedido` use la misma lógica de grupos que la pantalla de ventas (COMIDA, GASEOSAS, JUGOS, CERVEZAS, POSTRES, VINOS, VARIOS).
- Se modificó `pedido_cliente.html` para que muestre los títulos de los grupos y aplique la prioridad en COMIDA (shawarma → falafel → fatay → humus → kebbe → papas → resto → combos → pan/X mayor/adicional).
- **Resultado:** la pantalla del cliente ahora coincide exactamente con la de ventas en orden y precios.

### 🛑 Estado del stock de cervezas
- **Rubia:** 47 (incluye las Cero y Michelob que se sumaron).
- **IPA:** 18.
- **Roja:** 21.
- **Negra:** 7.
- **Cero y Michelob:** ya no existen como productos separados (se unificaron en Rubia).

### 📌 Pendientes
1. **Configurar el correo gratis en Cloudflare** (para los mails `@mdk-shawarma.com`).
2. **Dar de baja el VPS viejo de DonWeb** para que no sigan cobrando.
3. **Ver si DonWeb respondió al ticket** de reclamo.
4. **Integración con PedidosYa** (esperando credenciales por mail).

### 🛑 Reglas (siguen vigentes)
- ❌ **Nunca pegar `app.py` completo desde el chat** → se corta y rompe el sistema.
- ❌ **Nunca `git add .`** → siempre `git add archivo_especifico`.
- ✅ Verificar sintaxis antes de reiniciar: `python3 -c "import ast; ast.parse(open('app.py', encoding='utf-8').read()); print('SINTAXIS OK')"`.
- ✅ **Servidor nuevo:** RackNerd `198.44.125.27` (puerto 22, root).
- ✅ **Servidor viejo (DonWeb):** `149.50.154.101` (puerto 5028) — pendiente de baja.
- ✅ **DNS:** Cloudflare (`rene.ns.cloudflare.com` / `saanvi.ns.cloudflare.com`).


## 📌 IDEAS A FUTURO (ANOTADAS 12/11/2026)

### 🤖 Asistente de Menú para Clientes (Web de Pedidos)
- **Idea:** Agregar un botón flotante en la pantalla `/pedido` que diga "🤖 Consultar el Menú".
- **Función:** El cliente escribe una pregunta (ej: "¿Qué tiene el combo shawarma?") y la IA le responde al instante usando los datos reales del menú (precios, stock, ingredientes).
- **Tecnología:** Usar la misma API de Groq que ya tenemos (es rapidísima), pero con un prompt de sistema que le pase el menú actual.
- **Estado:** Pendiente para después de la integración con PedidosYa y la configuración del correo en Cloudflare.

### 🧠 Modelo NVIDIA Nemotron (Análisis de Negocio)
- **Idea:** Usar el modelo gratuito de NVIDIA (`build.nvidia.com/nvidia/nemotron-3-ultra-550b-a55b`) para hacer análisis profundos del negocio desde el Chat.
- **Función:** Preguntarle cosas como *"Analizá mis ventas del mes y decime qué plato promocionar"* o *"Generá un plan de marketing semanal basado en el historial"*.
- **Tecnología:** API de NVIDIA (gratuita hasta 40 pedidos por minuto).
- **Estado:** Pendiente. No es urgente. Se puede explorar cuando el sistema esté consolidado.

---

## ACTUALIZACIÓN 13/11/2026 (CIERRES, AVISO MEDIANOCHE E IDEAS)

### ✅ Arreglos en Cierre de Caja
- **Se eliminó el cierre mal cargado del 13/11:** La empleada puso $140.000 en efectivo cuando el sistema esperaba $0 (era un error de tipeo).
- **Se eliminó el cierre erróneo del 06/11:** Tenía $250.000 en efectivo cuando el sistema esperaba $17.500 (error de tipeo viejo).
- **Se cargó correctamente el cierre del 12/11:** $14.000 en efectivo y $50.000 en MercadoPago.
- **Horario de cierre:** Se confirmó que NO hay horario límite (la condición es a las 99:30, que nunca se cumple). La empleada puede hacer el cierre cuando termine el turno.

### ✅ Nuevo botón "🔒 Cierre de Caja" en el menú
- Se agregó el botón al menú de dueño en **13 archivos HTML** (chat, contador, cierre_caja, inicio, marketing, proveedores, gastos_fijos, clientes, gastos, recetas, stock, informe, productos).

### ✅ Aviso de medianoche en Ventas
- Se agregó un **cartel rojo de advertencia** en la pantalla de ventas (`ventas.html`).
- **Cuándo aparece:** Solo entre las **00:00 y las 06:00 hs** (después de la medianoche).
- **Qué dice:** *"⚠️ ATENCIÓN: Ya pasó la medianoche. Las próximas ventas se registrarán con la fecha del día siguiente. Si estás cerrando el turno de ayer, hacé el Cierre de Caja ahora."*
- **Para qué sirve:** Evita que la empleada cargue ventas de un turno con la fecha del día siguiente y descuadre la caja.

### 📌 Ideas a futuro (anotadas)
1. **Asistente de Menú para Clientes (Web de Pedidos):** Botón flotante en `/pedido` que diga "🤖 Consultar el Menú". El cliente escribe una pregunta y la IA (Groq) le responde con los datos reales del menú.
2. **Modelo NVIDIA Nemotron (Análisis de Negocio):** Usar el modelo gratuito de NVIDIA (`build.nvidia.com/nvidia/nemotron-3-ultra-550b-a55b`) para hacer análisis profundos del negocio desde el Chat (ej: "Analizá mis ventas del mes y decime qué plato promocionar").

### 📌 Pendientes
1. **Configurar el correo gratis en Cloudflare** (para los mails `@mdk-shawarma.com`).
2. **Dar de baja el VPS viejo de DonWeb** para que no sigan cobrando.
3. **Ver si DonWeb respondió al ticket** de reclamo.
4. **Integración con PedidosYa** (esperando credenciales por mail).

### 🛑 Reglas (siguen vigentes)
- ❌ **Nunca pegar `app.py` completo desde el chat** → se corta y rompe el sistema.
- ❌ **Nunca `git add .`** → siempre `git add archivo_especifico`.
- ✅ Verificar sintaxis antes de reiniciar: `python3 -c "import ast; ast.parse(open('app.py', encoding='utf-8').read()); print('SINTAXIS OK')"`.
- ✅ **Servidor nuevo:** RackNerd `198.44.125.27` (puerto 22, root).
- ✅ **Servidor viejo (DonWeb):** `149.50.154.101` (puerto 5028) — pendiente de baja.
- ✅ **DNS:** Cloudflare (`rene.ns.cloudflare.com` / `saanvi.ns.cloudflare.com`).

---

## ACTUALIZACIÓN 20/11/2026 (ZONA HORARIA, CIERRES Y VENTAS)

### ✅ Arreglos en las fechas y horarios
- **Hora del servidor:** Se configuró la zona horaria a `America/Argentina/Buenos_Aires`. El día ya no se corta a las 21:00 hs, sino a las 00:00 hs reales.
- **Ventas de la madrugada:** Se movieron **106 ventas** que se registraron antes del mediodía al día anterior. (Como el local no abre a la mañana, esas ventas pertenecían al turno de la noche anterior que se cobró tarde).
- **Día 16/11 (fantasma):** Se eliminó el día 16 que había quedado por error y sus ventas se pasaron al día 15.

### ✅ Arreglos en el Cierre de Caja
- **MercadoPago automático:** La empleada ahora solo carga el Efectivo. El sistema asume que el MercadoPago se cobró solo (porque entra directo a la cuenta bancaria), por lo que las diferencias ya no van a saltar en negativo.
- **Botón "Resetear Todo a 0":** Se arregló el código para que el botón deje en **9999** los productos de venta libre (shawarma, falafel, combos, papas, postres) y ponga en **0** el resto (bebidas e ingredientes).

### ✅ Arreglos en Ventas y Precios
- **Teléfono del cliente opcional:** Ahora se puede guardar un cliente solo con el nombre. El sistema ya no frena la venta si no se ingresa el teléfono.
- **Eliminación del 27.85% de PedidosYa:** Se eliminó el multiplicador automático. Ahora el sistema usa exactamente los precios cargados en la columna `precio_pedidosya` (si no hay precio cargado, usa el precio de mostrador).
- **Informe con desglose real:** El Informe ahora muestra el desglose (Efectivo, MercadoPago, PedidosYa, Mixto) calculado desde las ventas reales, y no desde lo que se cargó (o no) en el cierre de caja.

### ✅ Stock y Base de Datos
- Se reseteó todo el stock y se cargó el stock real contado por Sergio (bebidas, ingredientes, carne, pan).
- Se ajustaron las cervezas por color (Rubia 13, IPA 13, Roja 8, Negra 8).
- Se generó un **PDF con el historial completo de ventas** y se descargó en la compu de Sergio.

### 📌 Pendientes (para los próximos días)
1. **Instalar NSSM:** Configurar el puente de la impresora como un "Servicio de Windows" para que arranque solo al prender la compu del negocio.
2. **Herramienta de Gestión de Reputación:** Crear una pantalla en el sistema para evaluar los comentarios de Google/PedidosYa con IA (evaluar si son legales o solo opiniones).
3. **Integración con PedidosYa:** Esperando las credenciales de la API por parte de PedidosYa.

### 🛑 Reglas (siguen vigentes)
- ❌ **Nunca pegar `app.py` completo desde el chat** → se corta y rompe el sistema.
- ❌ **Nunca `git add .`** → siempre `git add archivo_especifico`.
- ✅ Verificar sintaxis antes de reiniciar: `python3 -c "import ast; ast.parse(open('app.py', encoding='utf-8').read()); print('SINTAXIS OK')"`.
- ✅ **Servidor nuevo:** RackNerd `198.44.125.27` (puerto 22, root).
- ✅ **Servidor viejo (DonWeb):** `149.50.154.101` (puerto 5028) — pendiente de baja.
- ✅ **DNS:** Cloudflare (`rene.ns.cloudflare.com` / `saanvi.ns.cloudflare.com`).

---

## ACTUALIZACIÓN 27/11/2026 (HORARIO OPERATIVO Y BLINDAJE DE BASE DE DATOS)

### ✅ Regla del Horario Operativo (Corte a las 11 AM)
- **Problema histórico:** Cuando la empleada hacía el cierre de caja o cobraba después de la medianoche (ej: 1:00 AM), el sistema guardaba esa plata con la fecha del día siguiente, descuadrando el informe y la caja.
- **Solución definitiva:** Se modificó el motor del sistema (`app.py`) para que **reste 11 horas a todas las fechas de guardado**.
  - El horario comercial ahora se rige de **11:00 AM a 23:59 PM**.
  - Si se cobra a las 02:00 AM, se guarda como del día anterior.
  - Si se cobra a las 10:59 AM, se guarda como del día anterior.
  - Aplica para ventas, cierres de caja y gastos.

### ✅ Blindaje total de la Base de Datos (`mdk.db`)
- **Problema:** El archivo `mdk.db` estaba subido a GitHub por error. Cada vez que hacíamos un `git reset --hard` o `git pull`, se sobrescribía con una versión de prueba vieja, perdiendo ventas y productos reales.
- **Solución:**
  1. Se eliminó `mdk.db` de GitHub (`git rm --cached`) y se agregó al `.gitignore`.
  2. Para actualizar el servidor sin perder datos, ahora se usa el **"truco del salvavidas"**:
     `cp mdk.db /tmp/mdk_salvavidas.db && git fetch origin && git reset --hard origin/main && cp /tmp/mdk_salvavidas.db mdk.db`
  3. Se blindó el `init_db.py` para que cree automáticamente las columnas `precio_pedidosya`, `monto_efectivo` y `monto_mercadopago` si faltan, sin romper el sistema.

### ✅ Precios de PedidosYa
- Se volvió a eliminar el multiplicador del **27.85%** en `app.py` (el `git reset` lo había restaurado por error).
- Ahora el sistema usa estrictamente la columna `precio_pedidosya` que se carga a mano desde Productos (si no hay precio cargado, cobra el de mostrador).

### ✅ Botón "Reponer" en Productos
- Se agregó el botón "➕ Reponer" a las 4 cervezas (Rubia, IPA, Roja, Negra) y a "Papas fritas (combo)".

### 📌 Pendientes
1. **Actualizar `PROYECTO.md`** y subir a GitHub.
2. **Instalar NSSM** en la compu del negocio (para que el puente de la impresora arranque solo con Windows).
3. **Herramienta de Gestión de Reputación** (evaluar comentarios con IA).
4. **Integración con PedidosYa** (esperando credenciales por mail).

### 🛑 Reglas (Siguen vigentes)
- ❌ **Nunca `git add .`** → siempre `git add archivo_especifico`.
- ❌ **Nunca usar `git reset --hard` en el servidor sin el "truco del salvavidas"** → borra la base de datos real.
- ✅ Verificar sintaxis antes de reiniciar: `python3 -c "import ast; ast.parse(open('app.py', encoding='utf-8').read()); print('SINTAXIS OK')"`.
- ✅ Si `git status` abre el visor `less`, usar `git --no-pager status` o apretar `q` para salir.

---

## ACTUALIZACIÓN 27/11/2026 (MÓDULO SOCIEDAD Y FIX DEFINITIVO DE HORA)

### ✅ Nuevo Módulo: "🤝 Sociedad" (Reparto de Ganancias)
- Se creó una nueva pestaña en el sistema llamada **Sociedad** (`/sociedad`) para calcular el reparto financiero entre Sergio (60%) y Ezequiel (40%).
- Se cargaron los datos históricos de Junio a Octubre 2026 (Facturación, Gastos, Pe.Ya y Retiros).
- La pantalla calcula automáticamente:
  - **Neto:** Facturación - Gastos.
  - **Ezequiel (40%):** Lo que le corresponde, lo que retiró y la diferencia (si la sociedad le debe o si retiró de más).
  - **Sergio (60%):** Lo que te corresponde y tu diferencia.
- **Cálculo automático para el futuro:** Se agregó un botón para crear un mes nuevo (ej: Diciembre 2026). El sistema va a buscar automáticamente las ventas, los gastos (variables + fijos) y PedidosYa de la base de datos y va a hacer la cuenta solo. (A partir de Diciembre se usará esta función).

### ✅ Fix Definitivo de Hora y Fechas (El problema de UTC)
- **Problema:** El servidor (Linux) usa la hora UTC por defecto. Al intentar ajustar las fechas, se estaba restando mal y las ventas de la tarde aparecían en la madrugada (o desaparecían de la pantalla).
- **Solución:** Se creó la función `get_fecha_operativa()` en `app.py`. Ahora el sistema usa la hora real de Argentina. Si se vende después de medianoche (antes de las 11:00 AM), se le resta 1 día a la fecha, pero mantiene la hora real.
- **Pantalla de Ventas:** Se modificó la consulta SQL de la ruta `/ventas` para que busque por la `fecha_operativa` y no por `date('now')` (que buscaba en hora UTC).

### ✅ Fix de Error 500 (IndexError) en Ventas
- **Problema:** Al confirmar una venta, el sistema tiraba Error 500 porque la consulta SQL de la venta no incluía la columna `precio_pedidosya`, y el código intentaba leerla.
- **Solución:** Se corrigió la consulta para que traiga las 3 columnas (`nombre, precio, precio_pedidosya`).

### ✅ Confirmación de Reglas Críticas
- **Base de datos protegida:** El archivo `mdk.db` sigue fuera de GitHub y se usa el "truco del salvavidas" para actualizar el servidor.
- **Historial limpio:** El sistema arranca oficialmente el 26/11/2026.

### 📌 Pendientes
1. **Instalar NSSM** en la compu del negocio (para que el puente de la impresora arranque solo con Windows).
2. **Herramienta de Gestión de Reputación** (evaluar comentarios con IA).
3. **Integración con PedidosYa** (esperando credenciales por mail).
4. **Configurar correo en Cloudflare.**

---

## ACTUALIZACIÓN 28/11/2026 (PEDIDOSYA CARGADOS Y BACKUP)

### ✅ Carga de PedidosYa (26 y 27 de Noviembre)
- Se cargaron **11 pedidos de PedidosYa** (25 productos) correspondientes al 26 y 27 de noviembre, extraídos del reporte CSV.
- Se adaptaron los nombres (ej: "Shawarma golden" -> "shawarma", "Falafel green fresh" -> "FALAFEL").
- Se descontó el stock de ingredientes correspondiente.

### ✅ Resumen Financiero (26/11 al 28/11)
- 💵 **Efectivo Local:** $571.600
- 📱 **MercadoPago Local:** $874.300
- 🛵 **PedidosYa (Online + Efectivo):** $476.000

### ✅ Backup de Seguridad
- Se descargó una copia de la base de datos actual en la compu de Sergio: `mdk.db.backup_28-11` (120 KB).

### ⚠️ Nota sobre el Informe Detallado
- Se intentó modificar el Informe para agregar un buscador y detalle de tickets, pero el código se rompió por un error de sintaxis (comillas).
- **Solución:** Se restauró el archivo `app.py` con `git checkout app.py`. El sistema volvió a funcionar.
- **Pendiente:** Volver a intentar la mejora del Informe con un método más seguro (por ejemplo, edición manual con Nano) en la próxima sesión.

### 📌 Pendientes (Próxima sesión)
1. **Instalar NSSM** en la compu del negocio para que la impresora arranque sola con Windows.
2. **Configurar correo en Cloudflare.**
3. **PedidosYa API** (esperando credenciales por mail).
4. **Mejorar el Informe** (buscador y detalle).
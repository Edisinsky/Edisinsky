<img width="100%" src="assets/portada.svg" alt="Eddy Castro, Software Engineer. Del requerimiento al servidor en producción." />

👋 Soy **Software Engineer** en Ecuador, con formación en la Escuela Politécnica Nacional. Desarrollo sistemas de gestión para empresas: facturación electrónica, contabilidad, bodegas, plantas de producción y control biométrico. Me ocupo del ciclo completo: levantar el requerimiento, modelar el dominio, programar, probar y desplegar.

<img width="100%" src="assets/tecnologias.svg" alt="Banda animada de tecnologías: Claude Code, .NET, TypeScript, React, Node.js, Next.js, Astro, Tailwind, Expo, Python, PostgreSQL, SQL Server, NestJS, Django, GitHub Actions, Cloudflare, Hono y MCP." />

## 🤖 Desarrollo con agentes

<img width="100%" src="assets/claude-code.svg" alt="Animación ilustrativa de una sesión de Claude Code: recibe un pedido, lee el contexto, reparte el trabajo a tres subagentes, revisa y termina con las pruebas en verde." />

Trabajo a diario con **Claude Code**. Yo defino el problema, la arquitectura y los criterios de aceptación. Los agentes exploran, implementan y revisan. Yo valido el resultado y las pruebas corren antes del despliegue.

<img width="100%" src="assets/agentes.svg" alt="Animación: un plan se reparte entre agentes que exploran, implementan y revisan; si las pruebas fallan, el trabajo vuelve al plan, y si pasan, llega a producción." />

- 📚 **Contexto versionado:** `CLAUDE.md` y `AGENTS.md` guardan las reglas de negocio y las decisiones de cada proyecto.
- 🧠 **Skills y subagentes:** procedimientos reutilizables para arquitectura, interfaz, pruebas y revisión de código.
- 🕸️ **Grafos de conocimiento:** el agente consulta cómo se relaciona el código antes de modificarlo.

## 🚀 Proyectos

Son sistemas privados hechos en equipo, así que explico el problema y la solución sin nombrar a los clientes.

### 🧾 Facturación electrónica como servicio

<img width="100%" src="assets/facturacion.svg" alt="Animación: una factura se firma, entra a una cola, el primer envío al SRI falla, se reintenta y queda autorizada." />

Un microservicio que firma y envía comprobantes al SRI para varias aplicaciones y empresas. Los envíos pasan por una cola persistente y cada petición lleva una clave de idempotencia, de modo que un corte de red no termina en una factura duplicada. También emite notas de crédito y controla el saldo disponible de cada factura.

`TypeScript` `Node.js` `SQL Server` `XAdES-BES`

### 🚚 Abastecimiento de bodegas por región

<img width="100%" src="assets/abastecimiento.svg" alt="Animación: un pedido avanza por supervisor, gerencia, despacho, guía de remisión y recepción." />

Cada campo pide a una bodega central, que despacha y factura. El sistema controla el presupuesto, la doble aprobación, los lotes y la guía de remisión. Se publica con despliegue azul/verde: la versión nueva solo recibe tráfico cuando responde bien, y volver a la anterior no interrumpe a nadie.

`.NET 10` `EF Core` `SQL Server` `GitHub Actions` `IIS`

### 🏭 Producción y costeo de lotes

<img width="100%" src="assets/costeo.svg" alt="Animación: el costo de un lote se reparte entre lomo, pulpa, costilla, molida y hueso según su valor de mercado. Los valores son ilustrativos." />

Reemplazó las hojas de Excel de una planta cárnica. El lote nace del XML de la factura de compra y el sistema calcula rendimiento, merma, costo por kilo y margen de cada corte. Para una planta de agua embotellada construí otro sistema de costeo por turno y lote, con Clean Architecture y pruebas de punta a punta.

`.NET 10` `Clean Architecture` `React` `Playwright`

### 🍽️ Control de comedores con huella

<img width="100%" src="assets/biometria.svg" alt="Animación: las huellas llegan a un agente en la PC; sin internet los registros esperan ahí y se envían a la web cuando vuelve la conexión." />

Registra quién comió, dónde y en qué horario, en varios sitios de operación. Un agente local lee los equipos ZKTeco y envía cada registro al instante. Si se cae internet, los guarda y los sincroniza después.

`.NET 10` `Python` `PostgreSQL` `ZKTeco`

### 🧩 Otros sistemas

<img width="100%" src="assets/otros.svg" alt="Animación en cuatro tarjetas: DConta equilibra debe y haber, DIKA Nexus intercambia mensajes, DIKA Nube reanuda una subida en pausa y Orbe lleva un ticket de abierto a resuelto." />

- ⚖️ **DConta:** contabilidad multiempresa donde cada documento genera un asiento cuadrado, con aislamiento de datos por empresa en PostgreSQL. `TypeScript` `Hono`
- 💬 **DIKA Nexus:** mensajería empresarial con canales, videollamadas y permisos según el organigrama, en web y móvil. `NestJS` `React` `Expo`
- ☁️ **DIKA Nube:** almacenamiento de archivos con cuotas, subidas reanudables y enlaces compartidos. `ASP.NET Core` `React`
- 🎫 **Orbe:** mesa de ayuda con historial inmutable de cada ticket. `Django` `React` `SQL Server`

## 🛠️ También uso

EF Core, Playwright, IIS, Windows Server y despliegue continuo con runners propios.

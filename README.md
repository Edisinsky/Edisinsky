<picture><source media="(max-width: 767px)" srcset="assets/portada-m.svg" /><img width="100%" src="assets/portada.svg" alt="Eddy Castro, Software Engineer. Sus sistemas giran alrededor de sus iniciales: facturación, biometría, bodegas, producción, contabilidad, mensajería, nube y tickets." /></picture>

<picture><source media="(max-width: 767px)" srcset="assets/presentacion-m.svg" /><img width="100%" src="assets/presentacion.svg" alt="Hola, soy Eddy. Convierto procesos de negocio en software que llega a producción. Software Engineer en Ecuador, con formación en la Escuela Politécnica Nacional. Me encargo de todo el recorrido: requisito, dominio, código, pruebas y despliegue." /></picture>

<picture><source media="(max-width: 767px)" srcset="assets/areas-m.svg" /><img width="100%" src="assets/areas.svg" alt="Áreas: facturación autorizada por el SRI, contabilidad, bodegas, producción y costos, biometría y agentes de IA con Claude Code." /></picture>

<img width="100%" src="assets/tecnologias.svg" alt="Tecnologías: Claude Code, C# y .NET, TypeScript, React, Node.js, Next.js, Astro, Tailwind, Expo, Python, PostgreSQL, SQL Server, NestJS, Django, GitHub Actions, Cloudflare, Hono y MCP." />

<h3><picture><source media="(max-width: 767px)" srcset="assets/titulo-agentes-m.svg" /><img width="100%" src="assets/titulo-agentes.svg" alt="Desarrollo con agentes. Yo defino el rumbo, los agentes ejecutan." /></picture></h3>

<img width="100%" src="assets/claude-code.svg" alt="Sesión ilustrativa de Claude Code: recibe un pedido, lee el contexto, reparte el trabajo a tres subagentes, revisa y termina con las pruebas en verde." />

<picture><source media="(max-width: 767px)" srcset="assets/practicas-m.svg" /><img width="100%" src="assets/practicas.svg" alt="Contexto versionado: CLAUDE.md y AGENTS.md guardan las reglas de negocio y las decisiones. Skills y subagentes reutilizables para arquitectura, interfaz, pruebas y revisión. Grafos de código: el agente consulta cómo se relaciona todo antes de modificar algo." /></picture>

<img width="100%" src="assets/agentes.svg" alt="Un plan se reparte entre agentes que exploran, implementan y revisan; si las pruebas fallan, vuelve al plan, y si pasan, llega a producción." />

<h3><picture><source media="(max-width: 767px)" srcset="assets/titulo-proyectos-m.svg" /><img width="100%" src="assets/titulo-proyectos.svg" alt="Proyectos. Sistemas privados, hechos en equipo." /></picture></h3>

<picture><source media="(max-width: 767px)" srcset="assets/impacto-m.svg" /><img width="100%" src="assets/impacto.svg" alt="Más de 10.000 personas en el padrón de los comedores, 9 comedores que registran con huella y 6 sistemas conectados al mismo facturador." /></picture>

<picture><source media="(max-width: 767px)" srcset="assets/facturacion-m.svg" /><img width="100%" src="assets/facturacion.svg" alt="Facturación electrónica como servicio. Detalle en la versión en texto." /></picture>

<picture><source media="(max-width: 767px)" srcset="assets/abastecimiento-m.svg" /><img width="100%" src="assets/abastecimiento.svg" alt="Abastecimiento de bodegas por región. Detalle en la versión en texto." /></picture>

<picture><source media="(max-width: 767px)" srcset="assets/costeo-m.svg" /><img width="100%" src="assets/costeo.svg" alt="Producción y costeo de lotes. Los valores del gráfico son ilustrativos. Detalle en la versión en texto." /></picture>

<picture><source media="(max-width: 767px)" srcset="assets/biometria-m.svg" /><img width="100%" src="assets/biometria.svg" alt="Control de comedores con huella. Detalle en la versión en texto." /></picture>

<img width="100%" src="assets/otros.svg" alt="Otros sistemas: DConta, DIKA Nexus, DIKA Nube y Orbe." />

<picture><source media="(max-width: 767px)" srcset="assets/otros-detalle-m.svg" /><img width="100%" src="assets/otros-detalle.svg" alt="Descripción y tecnologías de DConta, DIKA Nexus, DIKA Nube y Orbe. Detalle en la versión en texto." /></picture>

<h3><picture><source media="(max-width: 767px)" srcset="assets/titulo-herramientas-m.svg" /><img width="100%" src="assets/titulo-herramientas.svg" alt="También uso" /></picture></h3>

<p><img height="36" src="assets/tags/nextjs.svg" alt="Next.js" /> <img height="36" src="assets/tags/astro.svg" alt="Astro" /> <img height="36" src="assets/tags/tailwind.svg" alt="Tailwind" /> <img height="36" src="assets/tags/cloudflare.svg" alt="Cloudflare" /> <img height="36" src="assets/tags/windows-server.svg" alt="Windows Server" /></p>

<details>
<summary>📄 Versión en texto</summary>

- **Facturación electrónica como servicio.** Microservicio que firma comprobantes y los envía al SRI para varias aplicaciones y empresas. Trabaja con una cola persistente y claves de idempotencia: si se cae la red, la factura se reintenta y no se duplica. También emite notas de crédito y controla el saldo de cada factura. Sirve a equipos de ventas y contabilidad de varias empresas, y les evita digitar dos veces en el portal del SRI. TypeScript, Node.js, SQL Server, XAdES-BES.
- **Abastecimiento de bodegas por región.** Controla presupuesto, doble aprobación, lotes, guías de remisión y facturas entre una bodega central y las de cada campo. Sirve a bodegueros, cocineros, supervisores y gerentes de campo, muchos en zonas con mala conexión: cada quien ve qué espera su respuesta. Despliegue azul/verde sin interrupciones. C#, .NET, EF Core, SQL Server, GitHub Actions, IIS.
- **Producción y costeo de lotes.** Reemplazó las hojas de Excel de una planta cárnica: calcula rendimiento, merma, costo y margen por corte a partir del XML de la compra. También construí el costeo por turno y lote de una planta de agua embotellada. Permite a planta, compras y gerencia poner precios con el costo real a la vista. C#, .NET, Clean Architecture, React, Playwright.
- **Control de comedores con huella.** Un agente local lee los equipos de cada sitio, envía los registros al instante y, si se corta la conexión, los guarda y sincroniza al volver. Sirve a trabajadores de nueve comedores: evita comidas duplicadas y respalda cada consumo. C#, .NET, Python, PostgreSQL, ZKTeco.
- **DConta.** Contabilidad multiempresa con asientos cuadrados y datos aislados por empresa. Ayuda a contadores que llevan varias empresas a cerrar el mes sin descuadres. TypeScript, Hono, PostgreSQL.
- **DIKA Nexus.** Mensajería empresarial con canales, videollamadas y permisos según el organigrama. Reúne lo que antes se repartía entre WhatsApp, correo y otras herramientas. NestJS, React, Expo, PostgreSQL.
- **DIKA Nube.** Archivos con cuotas, subidas reanudables y enlaces compartidos. Da a cada persona un espacio propio para su trabajo. C#, .NET, React, SQL Server.
- **Orbe.** Mesa de ayuda con historial inalterable de cada ticket. Ordena los pedidos a Sistemas, que antes llegaban por correo y Excel. Django, React, SQL Server.

</details>

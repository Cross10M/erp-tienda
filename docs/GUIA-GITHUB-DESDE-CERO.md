# Subir el ERP a GitHub desde cero (para Miguel)

GitHub es como una libreta de versiones en la nube: guarda cada cambio con
fecha y autor, y permite que tu amigo trabaje en el mismo proyecto sin
pisarse. No necesitas saber programar para esto.

## 1. Cuenta y programa
1. Crea tu cuenta en github.com (si no tienes) con tu correo.
2. Instala **GitHub Desktop** desde desktop.github.com (es visual, sin
   comandos) e inicia sesión con tu cuenta.

## 2. Preparar la carpeta
1. Descomprime `erp-tienda-repo.zip` en una carpeta fija, por ejemplo
   `Documentos\erp-tienda`. Esa será tu carpeta de trabajo.
2. No metas ahí la base de datos con datos reales: el archivo `.gitignore`
   ya evita que se suba, pero revisa antes de cada subida.

## 3. Publicar el repositorio (privado)
1. En GitHub Desktop: **File → Add local repository** y elige la carpeta.
2. Si pregunta, acepta crear el repositorio (init).
3. Abajo a la izquierda escribe un resumen, por ejemplo
   `ERP Tienda v0.4.1`, y pulsa **Commit to main**.
4. Arriba pulsa **Publish repository**, deja marcada la opción
   **Keep this code private** y publica.

## 4. Invitar a tu amigo
1. En github.com abre tu repositorio → **Settings → Collaborators**.
2. **Add people**, escribe su usuario o correo y envía la invitación.
3. Él acepta y ya puede clonar el proyecto en su computadora.

## 5. Rutina de trabajo entre los dos
1. Antes de trabajar: **Fetch origin / Pull** (traer lo último).
2. Al terminar un cambio: Commit con resumen claro + **Push origin**.
3. Regla de oro: nunca editen el mismo archivo al mismo tiempo sin
   avisarse; si pasa, GitHub Desktop avisa y se resuelve juntos.
4. Cada versión que yo te entregue, tú la copias a la carpeta, haces
   Commit con el número de versión y Push. Así queda el historial.

## Seguridad
- Repositorio **privado** siempre: es tu negocio.
- Nunca subas contraseñas, la base con datos de clientes ni el archivo
  `.env` si algún día existe. El `.gitignore` ya los bloquea.
- Activa la verificación en dos pasos en tu cuenta de GitHub.

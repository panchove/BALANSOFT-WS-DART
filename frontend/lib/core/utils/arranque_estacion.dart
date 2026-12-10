/// Decisión de arranque de la estación: ¿hay que mover al usuario entre el
/// login y el asistente de configuración inicial?
///
/// Función pura (sin red ni `BuildContext`) para poder probarla aislada; la
/// llama `_verificarPrimeraVez()` en `main.dart` con lo que responde el backend.
///
/// Contexto (incidencia de la estación Windows reinstalada): la preferencia
/// `onboarding_completado` sobrevive a la desinstalación mientras la base de
/// datos se recrea vacía, así que la ruta inicial es solo una estimación y la
/// decisión real se toma contra el backend.
library;

/// Ruta del login (debe coincidir con la de `MaterialApp.routes`).
const String rutaLogin = '/login';

/// Ruta del asistente de configuración inicial.
const String rutaSetup = '/setup';

/// Devuelve la ruta a la que hay que navegar, o `null` si no hay que moverse.
///
/// - [configurada]: `true` si la estación ya tiene empresa, `false` si no, y
///   `null` si no se pudo saber (sin red, error inesperado).
/// - [rutaActual]: la ruta en la que está el usuario.
///
/// Reglas:
/// - Estado desconocido → no se mueve a nadie.
/// - Sin empresa y en el login → al asistente.
/// - Con empresa y en el asistente → al login (el asistente respondería 409
///   al crear el ADMIN y el usuario quedaría sin salida).
/// - En cualquier otro caso → no se navega.
String? destinoSegunEstadoEstacion({
  required bool? configurada,
  required String rutaActual,
}) {
  if (configurada == null) return null;
  if (!configurada && rutaActual == rutaLogin) return rutaSetup;
  if (configurada && rutaActual == rutaSetup) return rutaLogin;
  return null;
}

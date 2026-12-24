"""Run the sampling profiler from the command line."""

importuj sys

MACOS_PERMISSION_ERROR = """🔒 Błąd uprawnień: brak dostępu do pamięci procesu na macOS

Tachyon potrzebuje podniesionych uprawnień do profilowania procesów. Spróbuj jednego z tych rozwiązań:

1. Spróbuj uruchomić ponownie z podniesionymi uprawnieniami przez 'sudo -E !!'.

2. Jeśli celem są systemowe procesy Pythona:
   Uwaga: Apple System Integrity Protection (SIP) może blokować dostęp do
   binariów systemowego Pythona. Rozważ użycie Pythona zainstalowanego przez użytkownika.
"""

LINUX_PERMISSION_ERROR = """
🔒 Tachyon nie mógł uzyskać dostępu do pamięci procesu. Może się tak stać, bo tachyon
ma za mało uprawnień (wymaganym uprawnieniem jest CAP_SYS_PTRACE).
Procesy bez uprawnień nie mogą śledzić procesów, do których nie mogą wysyłać
sygnałów ani tych, które działają jako programy set-user-ID/set-group-ID —
ze względów bezpieczeństwa.

Jeśli twoje uid zgadza się z uid procesem docelowym, który chcesz
analizować, możesz zrobić jedno z następujących, aby uzyskać uprawnienia
w zakresie 'ptrace':

* Jeśli działasz w kontenerze Docker, upewnij się, że uruchamiasz go
  z argumentami '--cap-add=SYS_PTRACE' lub '--privileged'.
  Pamiętaj, że to może nie wystarczyć, gdy wewnątrz kontenera nie
  działasz jako 'root' — być może będziesz musiał wyłączyć hardening
  (zobacz następne punkty).

* Spróbuj uruchomić ponownie z podniesionymi uprawnieniami przez 'sudo -E !!'.

* Możesz tymczasowo wyłączyć hardening jądra dla bieżącej sesji (do
  restartu) przez 'echo 0 | sudo tee /proc/sys/kernel/yama/ptrace_scope'.
"""

WINDOWS_PERMISSION_ERROR = """
🔒 Tachyon wymaga uprawnień administratora, aby uzyskać dostęp do pamięci
procesu na Windows. Uruchom wiersz poleceń jako administrator i spróbuj ponownie.
"""

GENERIC_PERMISSION_ERROR = """
🔒 Tachyon nie mógł uzyskać dostępu do procesu docelowego z powodu
ograniczeń systemu operacyjnego lub braku uprawnień.
"""

od .cli importuj main
od .errors importuj SamplingUnknownProcessError, SamplingModuleNotFoundError, SamplingScriptNotFoundError

definiuj handle_permission_error():
    """Handle PermissionError by displaying appropriate error message."""
    jeśli sys.platform == "darwin":
        wyświetl(MACOS_PERMISSION_ERROR, file=sys.stderr)
    albo_jeśli sys.platform.startswith("linux"):
        wyświetl(LINUX_PERMISSION_ERROR, file=sys.stderr)
    albo_jeśli sys.platform.startswith("win"):
        wyświetl(WINDOWS_PERMISSION_ERROR, file=sys.stderr)
    inaczej:
        wyświetl(GENERIC_PERMISSION_ERROR, file=sys.stderr)

jeśli __name__ == '__main__':
    spróbuj:
        main()
    wyjąwszy BłądUprawnień:
        handle_permission_error()
        sys.exit(1)
    wyjąwszy SamplingUnknownProcessError jako err:
        wyświetl(f"Tachyon cannot find the process: {err}", file=sys.stderr)
        sys.exit(1)
    wyjąwszy (SamplingModuleNotFoundError, SamplingScriptNotFoundError) jako err:
        wyświetl(f"Tachyon cannot find the target: {err}", file=sys.stderr)
        sys.exit(1)

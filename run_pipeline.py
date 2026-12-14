import subprocess
import sys

def run_step(step_name, script_path):
    print(f"\nЗапуск шага: {step_name}")
    result = subprocess.run([sys.executable, script_path])
    if result.returncode != 0:
        print(f"Шаг {step_name} завершился с ошибкой. Остановка пайплайна.")
        sys.exit(1)

if __name__ == "__main__":
    run_step("prepare", "pipeline/prepare.py")
    run_step("evaluate", "pipeline/evaluate.py")
    run_step("validate", "pipeline/validate.py")
    run_step("publish", "pipeline/publish.py")
    print("\nПайплайн успешно завершен! Все шаги выполнены.")
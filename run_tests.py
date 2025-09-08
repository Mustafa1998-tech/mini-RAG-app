import sys
import subprocess

def run_tests():
    try:
        # Try running pytest directly
        print("Attempting to run tests with pytest...")
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "tests/", "-v"],
            capture_output=True,
            text=True
        )
        print("STDOUT:", result.stdout)
        print("STDERR:", result.stderr)
        print("Return code:", result.returncode)
        
        # If pytest fails, try running with unittest
        if result.returncode != 0:
            print("\nTrying with unittest...")
            result = subprocess.run(
                [sys.executable, "-m", "unittest", "discover", "tests"],
                capture_output=True,
                text=True
            )
            print("STDOUT:", result.stdout)
            print("STDERR:", result.stderr)
            print("Return code:", result.returncode)
            
    except Exception as e:
        print(f"Error running tests: {str(e)}")

if __name__ == "__main__":
    run_tests()

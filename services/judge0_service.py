import os
import time
import requests
import base64

class Judge0Service:
    def __init__(self):
        self.api_url = os.environ.get('JUDGE0_API_URL', 'https://judge0-ce.p.rapidapi.com')
        self.api_key = os.environ.get('JUDGE0_API_KEY')
        self.api_host = os.environ.get('JUDGE0_API_HOST', 'judge0-ce.p.rapidapi.com')
        
        self.language_map = {
            'c': 50,          # C (GCC 9.2.0)
            'cpp': 54,        # C++ (GCC 9.2.0)
            'java': 62,       # Java (OpenJDK 13.0.1)
            'python2': 70,    # Python 2.7.17
            'python3': 71,    # Python 3.8.1
            'sql': 82         # SQL (SQLite 3.27.2)
        }
    
    def get_language_id(self, language):
        """Get Judge0 language ID"""
        return self.language_map.get(language.lower(), 71)
    
    def submit_code(self, code, language, stdin='', expected_output=''):
        """Submit code for execution"""
        language_id = self.get_language_id(language)
        
        # Encode inputs
        source_code = base64.b64encode(code.encode()).decode()
        stdin_encoded = base64.b64encode(stdin.encode()).decode() if stdin else ''
        expected_output_encoded = base64.b64encode(expected_output.encode()).decode() if expected_output else ''
        
        headers = {
            'content-type': 'application/json',
            'X-RapidAPI-Key': self.api_key,
            'X-RapidAPI-Host': self.api_host
        }
        
        payload = {
            'language_id': language_id,
            'source_code': source_code,
            'stdin': stdin_encoded,
            'expected_output': expected_output_encoded
        }
        
        try:
            response = requests.post(
                f'{self.api_url}/submissions?base64_encoded=true&wait=false',
                json=payload,
                headers=headers
            )
            
            if response.status_code == 201:
                return response.json()
            else:
                return {'error': f'Submission failed: {response.status_code}'}
                
        except Exception as e:
            return {'error': str(e)}
    
    def get_submission(self, token):
        """Get submission result"""
        headers = {
            'X-RapidAPI-Key': self.api_key,
            'X-RapidAPI-Host': self.api_host
        }
        
        try:
            response = requests.get(
                f'{self.api_url}/submissions/{token}?base64_encoded=true',
                headers=headers
            )
            
            if response.status_code == 200:
                result = response.json()
                
                # Decode base64 outputs
                if result.get('stdout'):
                    result['stdout'] = base64.b64decode(result['stdout']).decode()
                if result.get('stderr'):
                    result['stderr'] = base64.b64decode(result['stderr']).decode()
                if result.get('compile_output'):
                    result['compile_output'] = base64.b64decode(result['compile_output']).decode()
                if result.get('message'):
                    result['message'] = base64.b64decode(result['message']).decode()
                
                return result
            else:
                return {'error': f'Failed to get submission: {response.status_code}'}
                
        except Exception as e:
            return {'error': str(e)}
    
    def execute_code(self, code, language, stdin='', expected_output='', timeout=10):
        """Submit and wait for execution result"""
        # Submit code
        submission = self.submit_code(code, language, stdin, expected_output)
        
        if 'error' in submission:
            return submission
        
        token = submission.get('token')
        if not token:
            return {'error': 'No token received'}
        
        # Poll for result
        start_time = time.time()
        while time.time() - start_time < timeout:
            result = self.get_submission(token)
            
            if 'error' in result:
                return result
            
            status_id = result.get('status', {}).get('id')
            
            # Status: 1=In Queue, 2=Processing
            if status_id not in [1, 2]:
                return result
            
            time.sleep(0.5)
        
        return {'error': 'Execution timeout'}
    
    def run_test_cases(self, code, language, test_cases):
        """Run code against multiple test cases"""
        results = []
        passed = 0
        
        for i, test_case in enumerate(test_cases):
            stdin = test_case.get('input', '')
            expected_output = test_case.get('output', '').strip()
            
            result = self.execute_code(code, language, stdin, expected_output)
            
            if 'error' in result:
                results.append({
                    'test_case': i + 1,
                    'status': 'Error',
                    'passed': False,
                    'error': result['error']
                })
                continue
            
            status = result.get('status', {}).get('description', 'Unknown')
            stdout = (result.get('stdout') or '').strip()
            stderr = result.get('stderr', '')
            
            # Check if test passed
            test_passed = False
            if status == 'Accepted':
                if expected_output:
                    test_passed = stdout == expected_output
                else:
                    test_passed = True
            
            if test_passed:
                passed += 1
            
            results.append({
                'test_case': i + 1,
                'status': status,
                'passed': test_passed,
                'input': stdin,
                'expected_output': expected_output,
                'actual_output': stdout,
                'error': stderr,
                'time': result.get('time'),
                'memory': result.get('memory')
            })
        
        return {
            'results': results,
            'passed': passed,
            'total': len(test_cases),
            'score': (passed / len(test_cases) * 100) if test_cases else 0
        }

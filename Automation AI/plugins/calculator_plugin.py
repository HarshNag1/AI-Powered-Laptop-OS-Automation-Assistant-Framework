import re
import math
from typing import Dict, List, Optional, Union
from ..plugins import BasePlugin

class CalculatorPlugin(BasePlugin):
    """Calculator plugin for NOVA AI Assistant."""
    
    def __init__(self, app):
        super().__init__(app)
        self.name = "Calculator"
        self.version = "1.0.0"
        self.pattern = re.compile(
            r'^\s*([-+]?\d*\.?\d+)\s*'  # First number
            r'([+\-*/%^!]|\*\*|//)'       # Operator
            r'\s*([-+]?\d*\.?\d+)?\s*$'  # Second number (optional for factorial)
        )
        
    def get_commands(self) -> Dict[str, dict]:
        return {
            "calculate": {
                "description": "Perform a calculation",
                "usage": "calculate [expression]"
            },
            "add": {
                "description": "Add two numbers",
                "usage": "add [number1] [number2]"
            },
            "subtract": {
                "description": "Subtract two numbers",
                "usage": "subtract [number1] [number2]"
            },
            "multiply": {
                "description": "Multiply two numbers",
                "usage": "multiply [number1] [number2]"
            },
            "divide": {
                "description": "Divide two numbers",
                "usage": "divide [number1] [number2]"
            },
            "power": {
                "description": "Raise a number to a power",
                "usage": "power [base] [exponent]"
            },
            "sqrt": {
                "description": "Calculate square root",
                "usage": "sqrt [number]"
            },
            "factorial": {
                "description": "Calculate factorial",
                "usage": "factorial [number]"
            },
            "sin": {
                "description": "Calculate sine (in radians)",
                "usage": "sin [angle]"
            },
            "cos": {
                "description": "Calculate cosine (in radians)",
                "usage": "cos [angle]"
            },
            "tan": {
                "description": "Calculate tangent (in radians)",
                "usage": "tan [angle]"
            },
            "log": {
                "description": "Calculate logarithm (base 10)",
                "usage": "log [number]"
            },
            "ln": {
                "description": "Calculate natural logarithm",
                "usage": "ln [number]"
            }
        }
    
    def handle_command(self, command: str, args: List[str]) -> Optional[str]:
        if not self.enabled:
            return None
            
        try:
            if command == "calculate" and args:
                expression = " ".join(args)
                return self.calculate_expression(expression)
                
            elif command in ["add", "plus"] and len(args) >= 2:
                a, b = map(float, args[:2])
                return f"{a} + {b} = {a + b}"
                
            elif command in ["subtract", "minus"] and len(args) >= 2:
                a, b = map(float, args[:2])
                return f"{a} - {b} = {a - b}"
                
            elif command in ["multiply", "times"] and len(args) >= 2:
                a, b = map(float, args[:2])
                return f"{a} × {b} = {a * b}"
                
            elif command in ["divide", "over"] and len(args) >= 2:
                a, b = map(float, args[:2])
                if b == 0:
                    return "Error: Division by zero"
                return f"{a} ÷ {b} = {a / b}"
                
            elif command in ["power", "pow"] and len(args) >= 2:
                a, b = map(float, args[:2])
                return f"{a} ^ {b} = {a ** b}"
                
            elif command == "sqrt" and args:
                x = float(args[0])
                if x < 0:
                    return "Error: Cannot calculate square root of a negative number"
                return f"√{x} = {math.sqrt(x)}"
                
            elif command == "factorial" and args:
                x = int(float(args[0]))
                if x < 0:
                    return "Error: Factorial is not defined for negative numbers"
                return f"{x}! = {math.factorial(x)}"
                
            elif command == "sin" and args:
                x = float(args[0])
                return f"sin({x}) = {math.sin(x)}"
                
            elif command == "cos" and args:
                x = float(args[0])
                return f"cos({x}) = {math.cos(x)}"
                
            elif command == "tan" and args:
                x = float(args[0])
                return f"tan({x}) = {math.tan(x)}"
                
            elif command == "log" and args:
                x = float(args[0])
                if x <= 0:
                    return "Error: Logarithm is not defined for non-positive numbers"
                return f"log({x}) = {math.log10(x)}"
                
            elif command == "ln" and args:
                x = float(args[0])
                if x <= 0:
                    return "Error: Natural logarithm is not defined for non-positive numbers"
                return f"ln({x}) = {math.log(x)}"
                
        except (ValueError, IndexError):
            return "Invalid input. Please check your command."
            
        return None
    
    def on_voice_command(self, text: str) -> bool:
        text = text.lower().strip()
        
        # Check for calculator-specific phrases
        if any(phrase in text for phrase in ["calculate", "what is", "what's", "how much is"]):
            # Try to extract and calculate the expression
            expression = self._extract_expression(text)
            if expression:
                try:
                    result = self.calculate_expression(expression)
                    if result:
                        self.app.show_response(f"{expression} = {result}")
                        self.app.speak(f"{expression} equals {result}")
                        return True
                except:
                    pass
                    
        # Check for direct calculation requests
        if self.pattern.match(text):
            try:
                result = self.calculate_expression(text)
                if result is not None:
                    self.app.show_response(f"{text} = {result}")
                    self.app.speak(f"{text} equals {result}")
                    return True
            except:
                pass
                
        return False
    
    def calculate_expression(self, expression: str) -> Union[float, int, str]:
        """Evaluate a mathematical expression."""
        # Clean up the expression
        expression = expression.strip().replace('×', '*').replace('÷', '/')
        
        # Handle factorial
        if '!' in expression:
            parts = expression.split('!', 1)
            if len(parts) == 2 and parts[1].strip() == '':
                num = float(parts[0].strip())
                if num < 0:
                    raise ValueError("Factorial is not defined for negative numbers")
                if not num.is_integer():
                    raise ValueError("Factorial is only defined for integers")
                return math.factorial(int(num))
        
        # Handle square root
        if expression.startswith('√'):
            num = float(expression[1:].strip())
            if num < 0:
                raise ValueError("Cannot calculate square root of a negative number")
            return math.sqrt(num)
        
        # Handle other operations
        try:
            # Use eval for simplicity (with safety checks)
            if any(op in expression for op in ['import', 'exec', 'eval', 'open', 'os.', 'sys.']):
                raise ValueError("Invalid operation")
                
            result = eval(expression, {
                '__builtins__': None,
                'math': math
            }, {
                'sin': math.sin,
                'cos': math.cos,
                'tan': math.tan,
                'sqrt': math.sqrt,
                'log': math.log10,
                'ln': math.log,
                'pi': math.pi,
                'e': math.e
            })
            
            # Return as int if it's a whole number
            if isinstance(result, float) and result.is_integer():
                return int(result)
            return result
            
        except Exception as e:
            # Try to parse simple expressions manually
            match = self.pattern.match(expression)
            if match:
                num1, op, num2 = match.groups()
                num1 = float(num1)
                num2 = float(num2) if num2 is not None else None
                
                if op == '+':
                    return num1 + num2
                elif op == '-':
                    return num1 - num2
                elif op == '*' or op == '×':
                    return num1 * num2
                elif op == '/' or op == '÷':
                    if num2 == 0:
                        raise ValueError("Division by zero")
                    return num1 / num2
                elif op == '**' or op == '^':
                    return num1 ** num2
                elif op == '//':
                    if num2 == 0:
                        raise ValueError("Division by zero")
                    return num1 // num2
                elif op == '%':
                    if num2 == 0:
                        raise ValueError("Modulo by zero")
                    return num1 % num2
                
            raise ValueError(f"Could not evaluate expression: {expression}")
    
    def _extract_expression(self, text: str) -> str:
        """Extract a mathematical expression from voice command text."""
        # Remove common phrases
        text = text.replace("calculate", "").replace("what is", "").replace("what's", "").replace("how much is", "").strip()
        
        # Replace words with operators
        text = (
            text.replace("plus", "+")
            .replace("minus", "-")
            .replace("times", "*")
            .replace("multiplied by", "*")
            .replace("divided by", "/")
            .replace("over", "/")
            .replace("to the power of", "**")
            .replace("squared", "**2")
            .replace("cubed", "**3")
            .replace("square root of", "√")
        )
        
        # Remove question marks and other non-math characters
        text = re.sub(r'[?\.,!]', '', text)
        
        # Handle factorial
        if "factorial" in text:
            num = re.search(r'\d+', text)
            if num:
                return f"{num.group(0)}!"
        
        # Try to match a simple expression
        if self.pattern.match(text):
            return text
            
        return ""

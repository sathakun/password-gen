# Kivy Password Generator

This project is a password generator application built using Python and Kivy. It generates secure passwords with customizable options and provides a user-friendly interface.

## Features

- Generates random passwords of specified length (default is 20 characters).
- Includes letters, numbers, and special characters in the password.
- User-friendly interface built with Kivy.
- Password strength assessment through entropy calculation.
- Configurable password policies.

## Installation

1. Clone the repository:
   ```
   git clone https://github.com/yourusername/kivy-password-generator.git
   ```
   
2. Navigate to the project directory:
   ```
   cd kivy-password-generator
   ```

3. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

## Usage

To run the application, execute the following command:
```
python src/main.py
```

Once the application is running, you can generate passwords by clicking the "Generate" button. The generated password will be displayed in the interface.

## Testing

To run the tests for the password generator, navigate to the `tests` directory and run:
```
python -m unittest test_generator.py
```

## Contributing

Contributions are welcome! Please feel free to submit a pull request or open an issue for any suggestions or improvements.

## License

This project is licensed under the MIT License. See the LICENSE file for more details.
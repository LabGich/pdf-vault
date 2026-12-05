
# PDF Vault

**Secure your PDF documents. Keep your privacy.**

A Python-based desktop application with a CustomTkinter graphical interface. It uses pypdf for PDF manipulation and cryptography-related libraries for secure document encryption. The application is designed to work offline.

The project aims to provide a simple, professional and completely offline PDF security experience, with support for individual and batch document processing.

## Project Status

**Current version:** 0.1.0  
**Development status:** Initial development  
**Platform:** Windows 11  
**Language:** Python

PDF Vault is currently under development. Features will be introduced and tested incrementally.

## Planned Features

- PDF file selection and management
- Password-based PDF encryption
- AES-256 encryption
- PDF decryption
- Batch PDF processing
- Password strength assessment
- Secure password generation
- Encryption and decryption verification
- Drag-and-drop file selection
- Processing progress indicators
- Modern desktop graphical interface
- Windows executable distribution

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Tkinter | Desktop graphical interface |
| pypdf | PDF processing and encryption |
| pytest | Automated testing |
| Ruff | Code quality and linting |
| PyInstaller | Windows executable packaging |

## Project Structure

```text
PDF_Vault/
│
├── src/
│   └── pdf_vault/
│       ├── core/
│       ├── services/
│       ├── ui/
│       └── utils/
│
├── tests/
├── resources/
│   └── icons/
│
├── input/
├── output/
│
├── pyproject.toml
├── README.md
└── .gitignore
```

## Getting Started

### Prerequisites

- Windows 11
- Python 3.11 or later
- Git

### Installation

Clone the repository:

```powershell
git clone YOUR_REPOSITORY_URL
cd PDF_Vault
```

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate the environment:

```powershell
.venv\Scripts\activate
```

Install the project and development dependencies:

```powershell
python -m pip install -e ".[dev]"
```

### Running the application

Application launch instructions will be added when the initial application entry point is implemented.

## Security and Privacy

PDF Vault is designed with a privacy-first approach.

- PDF documents are processed locally.
- Documents are not intentionally uploaded to external servers.
- Original PDF files remain unchanged during encryption.
- Encrypted documents retain their original filenames.
- Existing output files must never be silently overwritten.
- Passwords must not be stored in application logs.

**Important:** Losing a PDF encryption password may make the protected document permanently inaccessible. Always retain a secure backup of important documents and their passwords.

## Development Principles

PDF Vault follows these principles:

1. Separation of concerns.
2. Modular and maintainable architecture.
3. Secure handling of passwords and documents.
4. Automated testing of critical functionality.
5. Consistent coding standards.
6. Incremental development and version control.

## License

No license has been assigned yet.

## Project Roadmap

| Version | Focus |
|---|---|
| 0.1.0 | Project foundation |
| 1.0.0 | Core PDF encryption |
| 2.0.0 | Professional desktop interface |
| 3.0.0 | Decryption and advanced security |
| 4.0.0 | File integrity and application settings |
| 5.0.0 | Windows installer and distribution |

---

**PDF Vault**  
Built with Python. Designed for privacy.

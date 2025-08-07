# Receipt Generator

A Docker-based Python application that generates professional PDF receipts from JSON data using LaTeX. This application creates properly formatted cash sales receipts that match Malaysian business requirements.

## Features

- **Professional Layout**: Clean, business-appropriate receipt format
- **QR Code Integration**: Automatic QR code generation with payment details
- **Flexible Data Input**: JSON-based configuration for easy customization
- **LaTeX Rendering**: High-quality PDF output using LaTeX
- **Docker Support**: Containerized for easy deployment and consistent results
- **Amount in Words**: Automatic conversion of numerical amounts to words
- **Malaysian Format**: Specifically designed for Malaysian business requirements

## Quick Start

### Using Docker (Recommended)

1. **Build the Docker image:**
   ```bash
   docker build -t receipt-generator .
   ```

2. **Prepare your data:**
   - Copy and modify the provided `data.json` file with your receipt information
   - Save it as `receipt_data.json` (or any name you prefer)

3. **Generate a receipt:**
   ```bash
   docker run -v $(pwd):/app/output -v $(pwd)/receipt_data.json:/app/data.json receipt-generator
   ```

   The generated PDF will be saved in your current directory.

### Using Docker with Custom Data File

If you want to use a different data file name:

```bash
docker run -v $(pwd):/app/output -v $(pwd)/my_receipt.json:/app/data.json receipt-generator
```

## Data Structure

The application expects a JSON file with the following structure:

```json
{
  "company_name": "YOUR COMPANY NAME",
  "reg_no": "12345678",
  "tin_no": "D12345678901",
  "msic_code": "47520",
  "company_address": "YOUR COMPANY ADDRESS",
  "company_phones": "012-1234567 (Sales), 012-7654321 (Admin)",
  "company_email": "info@yourcompany.com",
  "customer_name": "Customer Name",
  "customer_phone": "012-9876543",
  "receipt_no": "CS2507/0898",
  "receipt_date": "24/07/2025",
  "payment_method": "TRF",
  "items": [
    {
      "desc": "Product Description",
      "qty": 2.0,
      "uom": "PCS",
      "u_price": 25.00,
      "discount": 0.00
    }
  ],
  "rounding_adj": 0.00,
  "amount_in_words": "MALAYSIAN RINGGIT FIFTY ONLY",
  "bank_name": "Maybank",
  "bank_account": "123456789012"
}
```

### Field Descriptions

| Field | Description | Required |
|-------|-------------|----------|
| `company_name` | Your business name | Yes |
| `reg_no` | Business registration number | Yes |
| `tin_no` | Tax identification number | Yes |
| `msic_code` | Malaysian Standard Industrial Classification code | Yes |
| `company_address` | Complete business address | Yes |
| `company_phones` | Contact phone numbers | Yes |
| `company_email` | Business email address | Yes |
| `customer_name` | Customer's name | Yes |
| `customer_phone` | Customer's phone number | Yes |
| `receipt_no` | Unique receipt number | Yes |
| `receipt_date` | Receipt date (DD/MM/YYYY format) | Yes |
| `payment_method` | Payment method (e.g., CASH, TRF, CARD) | Yes |
| `items` | Array of items sold | Yes |
| `rounding_adj` | Rounding adjustment amount | No (defaults to 0.00) |
| `amount_in_words` | Amount spelled out in words | No (auto-generated) |
| `bank_name` | Bank name for payments | Yes |
| `bank_account` | Bank account number | Yes |

### Item Structure

Each item in the `items` array should have:

```json
{
  "desc": "Item description",
  "qty": 1.0,
  "uom": "PCS",
  "u_price": 10.50,
  "discount": 0.00
}
```

## Installation & Development

### Prerequisites

- Docker (recommended)
- OR Python 3.10+ with LaTeX installation

### Local Development Setup

1. **Clone or download the project files**

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install LaTeX (Ubuntu/Debian):**
   ```bash
   sudo apt-get update
   sudo apt-get install texlive-latex-recommended texlive-fonts-recommended texlive-latex-extra
   ```

4. **Run locally:**
   ```bash
   python create_receipt.py --data your_data.json
   ```

## File Structure

```
receipt-generator/
├── create_receipt.py    # Main application script
├── data.json           # Sample data template
├── Dockerfile          # Docker configuration
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## Customization

### Modifying the Template

The receipt layout can be customized by editing the `LATEX_TEMPLATE` variable in `create_receipt.py`. The template uses LaTeX markup for formatting.

### Adding New Fields

1. Add the field to your JSON data structure
2. Update the LaTeX template to include the new field using `{field_name}` syntax
3. Ensure the field is sanitized in the `sanitize_latex()` function if it contains user input

### Styling Changes

Common customizations:
- **Colors**: Add LaTeX color packages and modify text colors
- **Fonts**: Change the font family in the LaTeX preamble
- **Layout**: Modify the minipage widths and spacing
- **Logo**: Add company logo using `\includegraphics{}`

## Troubleshooting

### Common Issues

1. **LaTeX Compilation Errors**
   - Check that all required fields are present in your JSON data
   - Ensure special characters are properly handled
   - Review the LaTeX log output for specific error messages

2. **QR Code Issues**
   - Verify that bank information is correctly formatted
   - Check that the QR code content doesn't exceed character limits

3. **Docker Permission Issues**
   ```bash
   # Fix file permissions after generation
   sudo chown $USER:$USER *.pdf
   ```

4. **Missing Output**
   - Ensure the output directory is properly mounted
   - Check Docker logs for error messages

### Debug Mode

To see detailed LaTeX compilation output, modify the subprocess calls in `create_receipt.py` to remove `capture_output=True`.

## Examples

### Basic Receipt
```bash
# Using the provided sample data
docker run -v $(pwd):/app/output -v $(pwd)/data.json:/app/data.json receipt-generator
```

### Multiple Items Receipt
Create a JSON file with multiple items:
```json
{
  "items": [
    {
      "desc": "ROUND BAR Y12 -6M",
      "qty": 2.00,
      "uom": "PCS",
      "u_price": 21.00,
      "discount": 0.00
    },
    {
      "desc": "PAINT BRUSH NYLON 2\"",
      "qty": 2.00,
      "uom": "PCS",
      "u_price": 1.50,
      "discount": 0.00
    }
  ]
}
```

## Contributing

1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

This project is open source and available under the [MIT License](LICENSE).

## Support

For issues and questions:
1. Check the troubleshooting section above
2. Review the LaTeX compilation logs
3. Create an issue with your JSON data (remove sensitive information) and error details

---

**Note**: This receipt generator is designed for Malaysian business requirements. Modify the template and data structure as needed for other regions or specific business needs.
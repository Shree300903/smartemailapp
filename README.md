# ✉️ Smart Email Writer

A smart email writing tool that generates professional emails based on your input using AI.

## 🚀 Features

- Generate professional emails with just a few details
- Multiple email types (General, Leave Request, Meeting Request, etc.)
- Customizable tone (Formal, Professional, Friendly, etc.)
- Date picker for time-sensitive emails
- Copy to clipboard functionality
- Clean and intuitive user interface

## 🛠️ Setup

1. Clone this repository
2. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```
3. Create a `.env` file in the project root and add your OpenAI API key:
   ```
   OPENAI_API_KEY=your_api_key_here
   ```
   
   Get your API key from [OpenAI](https://platform.openai.com/account/api-keys)

## 🚀 Running the App

Run the following command in your terminal:

```bash
streamlit run email_app.py
```

The app will open in your default web browser at `http://localhost:8501`

## 📝 How to Use

1. Fill in your name and the recipient's name
2. Select the email type and desired tone
3. Add details or key points for your email
4. For leave or meeting requests, select the appropriate dates
5. Click "Generate Email"
6. Review the generated email and click "Copy to Clipboard" to copy it

## 📦 Dependencies

- Python 3.7+
- streamlit
- openai
- python-dotenv
- pyperclip

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

## 🙏 Acknowledgments

- Built with [Streamlit](https://streamlit.io/)
- Powered by [OpenAI](https://openai.com/)

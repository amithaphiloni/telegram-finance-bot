import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters
import database

# --- Configuration ---
# Load environment variables from .env file
load_dotenv()

# Retrieve the token securely from the environment
TOKEN = os.getenv("BOT_TOKEN")

# Validation: Check if token exists
if not TOKEN:
    print("Error: BOT_TOKEN not found in .env file!")
    exit(1)

# Standard Help Message used in multiple places
HELP_MESSAGE = (
    "🤖 **How to use this bot:**\n\n"
    "🔹 **Add Expense:** Type amount & category (e.g., '50 Pizza')\n"
    "🔹 **View Total:** Type /total\n"
    "🔹 **History:** Type /history (to see IDs)\n"
    "🔹 **Delete:** Type /delete <ID> (e.g., /delete 5)"
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handler for the /start command.
    Initializes the DB and sends the help message.
    """
    database.init_db()

    # Using the constant variable we defined above
    await update.message.reply_text(f"Welcome! 💰\n{HELP_MESSAGE}", parse_mode='Markdown')


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Parses user text messages.
    Checks if the user is asking for help (e.g., 'hi') OR trying to add an expense.
    """
    # Get text, convert to lowercase and remove spaces for easy comparison
    text = update.message.text.lower().strip()

    # Check if the user is just saying hello or asking for help
    if text in ['hi', 'hello', 'help', 'היי', 'שלום']:
        await update.message.reply_text(HELP_MESSAGE, parse_mode='Markdown')
        return

    # --- Standard Expense Logic Starts Here ---
    try:
        # Re-fetch original text (case sensitive) for the category name
        original_text = update.message.text

        parts = original_text.split(" ", 1)
        if len(parts) < 2:
            await update.message.reply_text("⚠️ Invalid format. Use: Amount Category (e.g., 50 Pizza)")
            return

        amount = float(parts[0])
        category = parts[1]

        database.add_expense(amount, category)
        await update.message.reply_text(f"✅ Saved: {amount} for {category}")

    except ValueError:
        await update.message.reply_text("❌ First word must be a number! Example: 100 Groceries")


async def total_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Shows total spending broken down by category.
    """
    summary = database.get_category_summary()

    if not summary:
        await update.message.reply_text("Your list is empty! Start spending to see data.")
        return

    message = "📊 **Spending Summary:**\n"
    total_sum = 0

    for category, amount in summary:
        message += f"• {category}: {amount:.2f}\n"
        total_sum += amount

    message += f"\n💵 **Grand Total: {total_sum:.2f}**"

    await update.message.reply_text(message, parse_mode='Markdown')


async def history_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Shows the last 10 expenses with their IDs.
    """
    expenses = database.get_recent_expenses()

    if not expenses:
        await update.message.reply_text("No history yet.")
        return

    message = "📜 **Last 10 Expenses:**\n"
    message += "ID | Amount | Category\n"
    message += "---|--------|---------\n"

    for exp_id, amount, category, date in expenses:
        message += f"{exp_id} | {amount} | {category}\n"

    message += "\nTo delete an item, type: /delete <ID>"
    await update.message.reply_text(message)


async def delete_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Deletes an expense. Usage: /delete <id>
    """
    try:
        if not context.args:
            await update.message.reply_text("⚠️ Usage: /delete <ID> (Check /history to find the ID)")
            return

        expense_id = int(context.args[0])
        success = database.delete_expense(expense_id)

        if success:
            await update.message.reply_text(f"🗑️ Expense #{expense_id} deleted successfully.")
        else:
            await update.message.reply_text(f"❌ Could not find expense with ID {expense_id}.")

    except ValueError:
        await update.message.reply_text("❌ ID must be a number.")


if __name__ == '__main__':
    database.init_db()
    print("Bot is running...")

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("total", total_command))
    app.add_handler(CommandHandler("history", history_command))
    app.add_handler(CommandHandler("delete", delete_command))

    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))

    app.run_polling()
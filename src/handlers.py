"""Telegram command handlers"""

from telegram import Update, ParseMode
from telegram.ext import ContextTypes, ConversationHandler
from src.database import BugDatabase
from src.models import BugStatus

# Conversation states
AWAITING_BUG_TITLE = 1
AWAITING_BUG_DESCRIPTION = 2
AWAITING_STATUS_CHANGE = 3


class BugBotHandlers:
    """Handler class for bot commands"""
    
    def __init__(self, db: BugDatabase):
        self.db = db
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        user = update.effective_user
        welcome_message = f"""Bienvenue {user.first_name}! 👋

Je suis le bot de gestion des bugs. Voici mes commandes:

/new_bug - Créer un nouveau bug
/list_bugs - Voir tous les bugs
/open_bugs - Voir les bugs ouverts
/bug_details - Voir les détails d'un bug
/close_bug - Fermer un bug
/help - Afficher l'aide"""
        
        await update.message.reply_text(welcome_message)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        help_text = """📋 **Commandes disponibles:**

/start - Démarrer le bot
/new_bug - Créer un nouveau bug
/list_bugs - Voir tous les bugs
/open_bugs - Voir les bugs ouverts
/bug_details <id> - Voir les détails d'un bug spécifique
/update_status <id> <status> - Changer le statut d'un bug
/close_bug <id> - Fermer un bug
/help - Afficher cette aide

**Statuts disponibles:** open, in_progress, resolved, closed, reopened"""
        
        await update.message.reply_text(help_text, parse_mode=ParseMode.MARKDOWN)
    
    async def new_bug_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Start new bug creation process"""
        await update.message.reply_text(
            "Quel est le titre du bug?\n(Tapez /cancel pour annuler)"
        )
        return AWAITING_BUG_TITLE
    
    async def new_bug_title(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Store bug title and ask for description"""
        context.user_data['bug_title'] = update.message.text
        await update.message.reply_text(
            "Décrivez le bug en détail:\n(Tapez /cancel pour annuler)"
        )
        return AWAITING_BUG_DESCRIPTION
    
    async def new_bug_description(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Create bug with title and description"""
        title = context.user_data.get('bug_title')
        description = update.message.text
        user_id = update.effective_user.id
        
        bug = self.db.create_bug(title, description, user_id)
        
        response = f"""✅ **Bug créé avec succès!**

📌 ID: {bug.id}
📝 Titre: {bug.title}
📋 Description: {bug.description}
🏷️ Statut: {bug.status.value}
👤 Créé par: {user_id}
"""
        await update.message.reply_text(response, parse_mode=ParseMode.MARKDOWN)
        
        return ConversationHandler.END
    
    async def cancel(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Cancel current operation"""
        await update.message.reply_text("❌ Opération annulée.")
        return ConversationHandler.END
    
    async def list_bugs(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """List all bugs"""
        bugs = self.db.get_all_bugs()
        
        if not bugs:
            await update.message.reply_text("Aucun bug enregistré. ✨")
            return
        
        message = "🐛 **Liste de tous les bugs:**\n\n"
        for bug in bugs:
            message += f"ID: {bug.id} | {bug.title}\n"
            message += f"Statut: {bug.status.value}\n"
            message += f"Créé: {bug.created_at.strftime('%d/%m/%Y %H:%M')}\n\n"
        
        await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)
    
    async def open_bugs(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """List only open bugs"""
        bugs = self.db.get_all_bugs(BugStatus.OPEN)
        
        if not bugs:
            await update.message.reply_text("Aucun bug ouvert. ✨")
            return
        
        message = "🔴 **Bugs ouverts:**\n\n"
        for bug in bugs:
            message += f"ID: {bug.id} | {bug.title}\n"
            message += f"Créé: {bug.created_at.strftime('%d/%m/%Y %H:%M')}\n\n"
        
        await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)
    
    async def bug_details(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show bug details"""
        if not context.args:
            await update.message.reply_text(
                "Usage: /bug_details <id>\nExemple: /bug_details 1"
            )
            return
        
        try:
            bug_id = int(context.args[0])
        except ValueError:
            await update.message.reply_text("⚠️ L'ID doit être un nombre.")
            return
        
        bug = self.db.get_bug(bug_id)
        
        if not bug:
            await update.message.reply_text(f"❌ Bug #{bug_id} non trouvé.")
            return
        
        message = f"""📌 **Détails du bug #{bug.id}**

📝 **Titre:** {bug.title}
📋 **Description:** {bug.description}
🏷️ **Statut:** {bug.status.value}
👤 **Créé par:** {bug.created_by}
📅 **Créé:** {bug.created_at.strftime('%d/%m/%Y %H:%M')}
🔄 **Modifié:** {bug.updated_at.strftime('%d/%m/%Y %H:%M')}
"""
        
        await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)
    
    async def update_status(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Update bug status"""
        if len(context.args) < 2:
            await update.message.reply_text(
                "Usage: /update_status <id> <status>\n"
                "Statuts: open, in_progress, resolved, closed, reopened\n"
                "Exemple: /update_status 1 in_progress"
            )
            return
        
        try:
            bug_id = int(context.args[0])
            status_str = context.args[1].lower()
        except ValueError:
            await update.message.reply_text("⚠️ L'ID doit être un nombre.")
            return
        
        try:
            new_status = BugStatus(status_str)
        except ValueError:
            await update.message.reply_text(
                f"⚠️ Statut invalide: {status_str}\n"
                f"Statuts disponibles: {', '.join([s.value for s in BugStatus])}"
            )
            return
        
        success = self.db.update_bug_status(bug_id, new_status)
        
        if success:
            await update.message.reply_text(
                f"✅ Le bug #{bug_id} est maintenant: **{new_status.value}**",
                parse_mode=ParseMode.MARKDOWN
            )
        else:
            await update.message.reply_text(f"❌ Bug #{bug_id} non trouvé.")
    
    async def close_bug(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Close a bug"""
        if not context.args:
            await update.message.reply_text(
                "Usage: /close_bug <id>\nExemple: /close_bug 1"
            )
            return
        
        try:
            bug_id = int(context.args[0])
        except ValueError:
            await update.message.reply_text("⚠️ L'ID doit être un nombre.")
            return
        
        success = self.db.update_bug_status(bug_id, BugStatus.CLOSED)
        
        if success:
            await update.message.reply_text(f"✅ Le bug #{bug_id} est fermé.")
        else:
            await update.message.reply_text(f"❌ Bug #{bug_id} non trouvé.")
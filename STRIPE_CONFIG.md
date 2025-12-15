# Configuration Stripe pour TuniSpeak

## 🎯 Fonctionnalités Implémentées

### 1. Accès Gratuit pour Étudiants ESPRIT/ESPRIM
- **Tous les emails `@esprit.tn` et `@esprim.tn`** ont accès **GRATUIT** à tous les plans (Bronze, Silver, Gold, Platinum)
- Activation automatique sans paiement
- Période: 1 an renouvelable

### 2. Paiements Stripe pour Autres Utilisateurs
- Intégration complète avec Stripe Checkout
- Support paiements mensuels et annuels
- Gestion automatique des abonnements
- Webhooks pour synchronisation

## 📋 Configuration Stripe (Optionnelle)

### Étape 1: Créer un Compte Stripe
1. Allez sur [https://stripe.com](https://stripe.com)
2. Créez un compte (gratuit en mode test)
3. Activez le mode Test

### Étape 2: Obtenir les Clés API
1. Allez dans **Développeurs** → **Clés API**
2. Copiez:
   - **Clé secrète** (sk_test_...)
   - **Clé publiable** (pk_test_...)

### Étape 3: Configurer les Webhooks
1. Allez dans **Développeurs** → **Webhooks**
2. Cliquez sur **Ajouter un endpoint**
3. URL: `https://votre-domaine.com/api/webhook/stripe`
4. Événements à écouter:
   - `checkout.session.completed`
   - `customer.subscription.updated`
   - `customer.subscription.deleted`
   - `invoice.payment_failed`
5. Copiez le **Secret de signature** (whsec_...)

### Étape 4: Ajouter les Clés dans .env
Créez un fichier `.env` à la racine du projet:

```env
# Stripe Configuration
STRIPE_SECRET_KEY=sk_test_votre_cle_secrete
STRIPE_PUBLIC_KEY=pk_test_votre_cle_publique
STRIPE_WEBHOOK_SECRET=whsec_votre_secret_webhook
```

## 🚀 Utilisation

### Pour les Étudiants ESPRIT/ESPRIM
1. Inscription avec email `@esprit.tn` ou `@esprim.tn`
2. Sélection de n'importe quel plan
3. **Accès gratuit accordé automatiquement** ✅
4. Redirection vers le chat

### Pour les Autres Utilisateurs
1. Inscription avec n'importe quel email
2. Sélection d'un plan
3. Redirection vers **Stripe Checkout** 💳
4. Paiement sécurisé
5. Retour automatique → Accès activé

## 🧪 Mode Test (Sans Stripe)

Si vous ne configurez pas Stripe:
- Le système fonctionne quand même
- Les paiements ne sont pas traités
- **Seuls les emails @esprit.tn et @esprim.tn** auront accès gratuit
- Les autres utilisateurs verront une erreur "Payment service not available"

## 📊 Tarification

| Plan | Prix Mensuel | Prix Annuel | Technologie |
|------|-------------|-------------|-------------|
| Bronze | Gratuit | Gratuit | TF-IDF + QA Extractif |
| Silver | $29.99 | $299.99 | GPT-3.5 + Re-ranking |
| Gold | $79.99 | $799.99 | GPT-4 + Fine-tuning |
| Platinum | $199.99 | $1,999.99 | GPT-4o + RAG Avancé |

**Note**: Tous les plans sont **GRATUITS** pour les emails `@esprit.tn`

## 🔒 Sécurité

- Authentification JWT pour toutes les requêtes
- Vérification de signature Stripe pour webhooks
- Aucune carte bancaire stockée (géré par Stripe)
- Emails ESPRIT vérifiés côté serveur

## 📝 Endpoints API

### Créer une Session de Paiement
```http
POST /api/create-checkout-session
Authorization: Bearer {token}
Content-Type: application/json

{
  "tier": "silver",
  "billing_period": "monthly"
}
```

**Réponse pour @esprit.tn:**
```json
{
  "success": true,
  "free_access": true,
  "message": "Accès gratuit accordé aux étudiants ESPRIT",
  "tier": "silver",
  "redirect_url": "/chat?tier=silver"
}
```

**Réponse pour autres emails:**
```json
{
  "success": true,
  "free_access": false,
  "session_id": "cs_test_...",
  "checkout_url": "https://checkout.stripe.com/..."
}
```

### Vérifier le Statut d'Abonnement
```http
GET /api/subscription/status
Authorization: Bearer {token}
```

**Réponse:**
```json
{
  "has_subscription": true,
  "tier": "platinum",
  "status": "active",
  "current_period_end": "2026-12-07T00:00:00",
  "is_esprit_student": true,
  "free_access": true
}
```

## 🛠️ Développement

### Tester les Webhooks en Local
Utilisez Stripe CLI:

```bash
# Installation
stripe login

# Écouter les webhooks
stripe listen --forward-to localhost:8000/api/webhook/stripe

# Copier le secret webhook affiché et l'ajouter dans .env
```

### Cartes de Test Stripe
- **Succès**: 4242 4242 4242 4242
- **Échec**: 4000 0000 0000 0002
- **3D Secure**: 4000 0027 6000 3184

Date d'expiration: N'importe quelle date future
CVC: N'importe quel 3 chiffres

## 📞 Support

Pour toute question sur la configuration Stripe:
- Documentation Stripe: [https://stripe.com/docs](https://stripe.com/docs)
- Support: support@esprit.tn

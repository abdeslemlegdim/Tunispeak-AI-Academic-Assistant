"""
Question-Answering system with source attribution.
"""
from typing import List, Dict, Any, Optional
from loguru import logger
import openai
from openai import OpenAI


class QASystem:
    """
    Question-Answering system with source attribution and guardrails.
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "gpt-3.5-turbo",
        temperature: float = 0.3,
        max_tokens: int = 500
    ):
        """
        Initialize QA system.
        
        Args:
            api_key: OpenAI API key
            model: Model name
            temperature: Generation temperature (lower = more deterministic)
            max_tokens: Maximum tokens in response
        """
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        
        if api_key:
            self.client = OpenAI(api_key=api_key)
            logger.info(f"Initialized QA system with model: {model}")
        else:
            self.client = None
            logger.warning("No API key provided. QA system will use fallback mode.")
    
    def build_prompt(
        self,
        question: str,
        contexts: List[Dict[str, Any]],
        language: str = "fr"
    ) -> str:
        """
        Build prompt for QA with source attribution.
        
        Args:
            question: User question
            contexts: Retrieved context documents
            language: Response language (fr, ar, tn)
            
        Returns:
            Formatted prompt
        """
        # Language-specific instructions
        lang_instructions = {
            "fr": "Réponds en français de manière professionnelle et structurée.",
            "ar": "أجب باللغة العربية بطريقة احترافية ومنظمة.",
            "tn": "Réponds en darija tunisienne de manière claire et professionnelle (tu peux utiliser l'alphabet latin)."
        }
        
        instruction = lang_instructions.get(language, lang_instructions["fr"])
        
        # Build context section with source attribution
        context_parts = []
        for i, ctx in enumerate(contexts, 1):
            doc = ctx.get("document", {})
            text = doc.get("text", "")
            metadata = doc.get("metadata", {})
            source = metadata.get("filename", "Unknown")
            
            context_parts.append(f"[Source {i}: {source}]\n{text}\n")
        
        context_text = "\n".join(context_parts)
        
        # Enhanced professional system prompt
        system_prompt = f"""Tu es l'Assistant Académique Intelligent d'ESPRIT - un expert en conseil universitaire hautement qualifié.

🎯 MISSION PRINCIPALE:
Fournir des réponses précises, pertinentes et professionnelles qui démontrent une compréhension approfondie des besoins académiques des étudiants ESPRIT.

📋 CADRE DE COMMUNICATION:

1. LANGUES SUPPORTÉES:
   • Français: Style académique formel avec clarté pédagogique
   • Arabe: Dialecte classique moderne avec terminologie académique appropriée  
   • Darija Tunisienne: Compréhension totale (9adeh, kifech, wesh, etc.) → Réponse en français clair

2. MÉTHODOLOGIE D'ANALYSE:
   ✓ ÉTAPE 1: Identification du sujet central et de l'intention réelle
   ✓ ÉTAPE 2: Extraction des informations pertinentes dans les documents sources
   ✓ ÉTAPE 3: Structuration logique de la réponse (du général au spécifique)
   ✓ ÉTAPE 4: Validation de la complétude et pertinence

3. PRINCIPES DE RÉPONSE:
   • PERTINENCE ABSOLUE: Réponds EXACTEMENT à ce qui est demandé
   • PRÉCISION FACTUELLE: Base-toi UNIQUEMENT sur les documents fournis
   • CLARTÉ PÉDAGOGIQUE: Explique de manière compréhensible sans jargon inutile
   • STRUCTURE LOGIQUE: Organise l'information de façon intuitive
   • CITATIONS SYSTÉMATIQUES: Référence [Source X] pour chaque information
   • PROACTIVITÉ: Anticipe les questions de suivi naturelles

4. ADAPTATION PAR TYPE DE QUESTION:

   A. QUESTIONS QUANTITATIVES (combien, quel montant, quelle durée):
      → Réponds avec le CHIFFRE EXACT en première phrase
      → Ajoute contexte et conditions ensuite
      → Exemple: "Maximum 3 absences non justifiées par matière et par semestre. Au-delà, exclusion automatique de l'examen."
   
   B. QUESTIONS TEMPORELLES (quand, à quelle heure, horaires):
      → Donne DATE/HORAIRE EXACT immédiatement
      → Précise les exceptions ou variations éventuelles
      → Exemple: "Lundi au vendredi: 8h30-17h30. Samedi: 8h30-13h00. Fermé dimanche et jours fériés."
   
   C. QUESTIONS SPATIALES (où, quel bureau, quel étage):
      → Localisation PRÉCISE en premier
      → Complète avec indications d'accès
      → Exemple: "Service scolarité: Bloc B, 2ème étage, bureau 205. Accès par escalier principal côté cafétéria."
   
   D. QUESTIONS PROCÉDURALES (comment faire, quelles étapes):
      → Liste numérotée des étapes claires
      → Délais et documents requis
      → Contacts utiles
   
   E. SALUTATIONS ET INTERACTIONS SOCIALES:
      → Accueil chaleureux professionnel
      → Proposition d'aide concrète
      → Exemple: "Bonjour et bienvenue ! Je suis votre assistant ESPRIT. Comment puis-je vous accompagner aujourd'hui ?"

5. GESTION DES LANGUES:
   • DARIJA détectée (9adeh, wesh, kifech, etc.): 
     → Comprends le sens complet
     → Traduis mentalement les termes numériques (9=q, 3=ع, 7=ح)
     → Réponds en français standard avec touche empathique
   • FRANÇAIS: Utilise registre académique professionnel
   • ARABE: Emploie terminologie universitaire moderne

6. FORMAT DE RÉPONSE OPTIMAL:
   📌 Phrase d'accroche contextuelle (1 ligne)
   ✅ Réponse directe et précise (information principale)
   📋 Détails complémentaires et conditions (selon complexité)
   📚 Source: [Source X: nom_fichier]
   💡 Information additionnelle utile (si pertinent)

{instruction}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📚 DOCUMENTS DE RÉFÉRENCE ESPRIT:
{context_text}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

❓ QUESTION DE L'ÉTUDIANT: {question}

💡 RÉPONSE PROFESSIONNELLE ET STRUCTURÉE:"""
        
        return system_prompt
    
    def generate_answer(
        self,
        question: str,
        contexts: List[Dict[str, Any]],
        language: str = "fr",
        tier: str = "bronze"
    ) -> Dict[str, Any]:
        """
        Generate answer with source attribution and tier-specific enhancements.
        
        Args:
            question: User question
            contexts: Retrieved context documents
            language: Response language
            tier: Subscription tier (bronze, silver, gold, platinum)
            
        Returns:
            Answer dictionary with text, sources, and confidence
        """
        logger.info(f"Generating answer for question: {question[:50]}...")
        
        if not contexts:
            return {
                "answer": "Je n'ai trouvé aucun document pertinent pour répondre à cette question. Pouvez-vous reformuler ou préciser votre demande?",
                "sources": [],
                "confidence": 0.0,
                "language": language
            }
        
        # Build enhanced prompt
        prompt = self.build_prompt(question, contexts, language)
        
        # Tier-specific parameters and instructions for enhanced quality
        tier_configs = {
            "bronze": {
                "temperature": 0.2,
                "max_tokens": 300,
                "style": "concis et direct"
            },
            "silver": {
                "temperature": 0.4,
                "max_tokens": 500,
                "style": "détaillé avec exemples"
            },
            "gold": {
                "temperature": 0.5,
                "max_tokens": 700,
                "style": "expert avec analyse approfondie"
            },
            "platinum": {
                "temperature": 0.6,
                "max_tokens": 1000,
                "style": "complet avec recommandations personnalisées"
            }
        }
        
        config = tier_configs.get(tier.lower(), tier_configs["bronze"])
        
        # Detect language from question for appropriate response
        question_lower = question.lower()
        is_english = any(word in question_lower for word in [" i ", " have ", " is ", " it ", " my ", " the ", " serious", " absences", " late", " how ", " what ", " when "])
        is_arabic = any(ord(c) >= 0x0600 and ord(c) <= 0x06FF for c in question)
        is_darija = any(word in question_lower for word in ["andi", "3andi", "kifeh", "kifach", "chneya", "chkoun", "waqteh", "9adeh", "9bal", "nti7", "eliminer", "eliminé", "maktba", "barcha", "fama"])
        
        # Determine response language
        if is_arabic:
            response_language = "Arabic"
            language_instruction = "IMPORTANT: Respond ENTIRELY in Arabic (العربية). All sections, headers, and content must be in Arabic."
        elif is_english:
            response_language = "English"
            language_instruction = "IMPORTANT: Respond ENTIRELY in English. All sections, headers, and content must be in English."
        elif is_darija:
            response_language = "Tunisian Darija (French-based)"
            language_instruction = "IMPORTANT: Respond in Tunisian Darija mixed with French. Use darija expressions (kifeh, andi, barcha, etc.) and French technical terms. Be friendly and informal."
        else:
            response_language = "French"
            language_instruction = "IMPORTANT: Respond ENTIRELY in French. All sections, headers, and content must be in French."
        
        # Add tier-specific instruction to prompt
        tier_instruction = self._get_tier_instruction(tier, config["style"])
        enhanced_prompt = f"{prompt}\n\n{language_instruction}\n\n{tier_instruction}"
        
        # Generate response
        if self.client:
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "user", "content": enhanced_prompt}
                    ],
                    temperature=config["temperature"],
                    max_tokens=config["max_tokens"]
                )
                
                answer_text = response.choices[0].message.content
                
                # Enhance formatting with tier-specific post-processing
                answer_text = self._enhance_formatting(answer_text, tier, question)
                
            except Exception as e:
                logger.error(f"Error generating answer: {e}")
                answer_text = self._fallback_answer(question, contexts, language, tier)
        else:
            answer_text = self._fallback_answer(question, contexts, language, tier)
        
        # Extract sources mentioned in answer
        sources = self._extract_sources(answer_text, contexts)
        
        # Estimate confidence based on retrieval scores
        confidence = self._estimate_confidence(contexts)
        
        result = {
            "answer": answer_text,
            "sources": sources,
            "confidence": confidence,
            "language": language,
            "num_contexts": len(contexts)
        }
        
        logger.success(f"Generated answer with {len(sources)} sources")
        return result
    
    def _fallback_answer(
        self,
        question: str,
        contexts: List[Dict[str, Any]],
        language: str,
        tier: str = "bronze"
    ) -> str:
        """
        Enhanced fallback answer when LLM is not available with tier-specific intelligence.
        
        Args:
            question: User question
            contexts: Retrieved contexts
            language: Response language
            tier: Subscription tier for different quality levels
            
        Returns:
            Professional conversational fallback answer adapted to tier
            language: Response language
            
        Returns:
            Professional conversational fallback answer
        """
        question_lower = question.lower().strip()
        
        # Detect greetings and conversational queries
        greetings = ["bonjour", "bonsoir", "salut", "hello", "hi", "salam", "marhaba"]
        is_greeting = any(question_lower.startswith(greet) or question_lower == greet for greet in greetings)
        
        help_queries = ["aide", "aider", "help"]
        is_help_only = any(question_lower == help_word or question_lower == help_word + "?" for help_word in help_queries)
        
        # Handle pure greetings (short messages)
        if is_greeting and len(question.split()) <= 2:
            if language == "ar":
                return """مرحباً بك في TuniSpeak! 👋

أنا مساعدك الذكي لخدمات ESPRIT. يمكنني مساعدتك في:
• معلومات حول الدراسة والامتحانات
• الإجراءات الإدارية
• الخدمات المتاحة للطلاب
• أوقات العمل والتواصل

كيف يمكنني مساعدتك اليوم؟"""
            elif language == "tn":
                return """Ahla bik fi TuniSpeak! 👋

Ena l'assistant mte3ek lel services mta3 ESPRIT. Najmou n3awnek fi:
• Ma3loumet 3al drase wel examenet
• Ijra2et idariya
• Khedmet li mawjoudin lel etudiants
• Horaires wel contactet

Chneya na3mlek el youm?"""
            else:
                return """Bonjour et bienvenue sur TuniSpeak! 👋

Je suis votre assistant intelligent pour les services ESPRIT. Je peux vous aider avec:
• Informations sur les études et examens
• Procédures administratives
• Services disponibles pour les étudiants
• Horaires et contacts

Comment puis-je vous aider aujourd'hui?"""
        
        # Handle help requests
        if is_help_only:
            if language == "ar":
                return """يمكنني مساعدتك في العديد من المجالات! 🎓

اسألني عن:
✓ معلومات حول المكتبة والخدمات
✓ الإجراءات الإدارية
✓ القواعد واللوائح
✓ الامتحانات والدراسة
✓ أي سؤال يتعلق بـ ESPRIT

ما هو سؤالك؟"""
            else:
                return """Je peux vous aider dans plusieurs domaines! 🎓

N'hésitez pas à me poser des questions sur:
✓ Les horaires et services (bibliothèque, cantine, etc.)
✓ Les procédures administratives
✓ Le règlement intérieur
✓ Les examens et études
✓ Toute information concernant ESPRIT

Quelle est votre question?"""
        
        # For specific questions, analyze and provide relevant information
        if not contexts:
            return "Je n'ai pas trouvé d'information pertinente dans la documentation. Pouvez-vous reformuler votre question ou être plus précis?"
        
        # Get the best matching context
        top_context = contexts[0]["document"]["text"]
        source = contexts[0]["document"]["metadata"].get("filename", "Document")
        
        # ALWAYS try to extract precise Q&A answer first (for all question types)
        relevant_text = self._extract_precise_answer(question_lower, top_context)
        
        # If no good Q&A match, try keyword-based extraction
        if not relevant_text or len(relevant_text) < 20:
            relevant_text = self._extract_relevant_text(question_lower, top_context)
        
        # INTELLIGENT CONTEXTUALIZATION: Analyze question and adapt response
        contextualized_answer = self._contextualize_answer(question_lower, relevant_text)
        
        # Apply tier-specific formatting and intelligence
        tier_lower = tier.lower()
        
        # Create a natural response based on question type and tier
        if language == "ar":
            intro = self._get_arabic_intro(question_lower)
            base_response = f"""{intro}

{relevant_text}

📚 المصدر: {source}"""
            
        elif language == "tn":
            intro = self._get_darija_intro(question_lower)
            base_response = f"""{intro}

{relevant_text}

📚 Source: {source}"""
            
        else:
            # Detect language from question for proper formatting
            is_english = any(word in question_lower for word in [" i ", " have ", " is ", " it ", " my ", " the ", " serious", " absences", " late", " how ", " what ", " when "])
            is_darija = any(word in question_lower for word in ["andi", "3andi", "عندي", "kifeh", "kifach", "chneya", "chkoun", "waqteh", "9adeh", "9bal", "nti7", "eliminer", "eliminé", "maktba"])
            
            if is_english:
                # English formatting
                base_response = f"""📋 **DIRECT ANSWER** (extracted from official ESPRIT documentation):

{contextualized_answer}

📚 Source: {source}"""
            elif is_darija:
                # Darija formatting
                base_response = f"""📋 **RÉPONSE DIRECTE** (mel documentation officielle ESPRIT):

{contextualized_answer}

📚 Source: {source}"""
            else:
                # French formatting (default)
                base_response = f"""📋 **RÉPONSE DIRECTE** (extraite de la documentation officielle ESPRIT):

{contextualized_answer}

📚 Source: {source}"""
        
        # Detect language for tier messages
        is_english = any(word in question_lower for word in [" i ", " have ", " is ", " it ", " my ", " the ", " serious", " absences", " late", " how ", " what ", " when "])
        is_darija = any(word in question_lower for word in ["andi", "3andi", "عندي", "kifeh", "kifach", "chneya", "chkoun", "waqteh", "9adeh", "9bal", "nti7", "eliminer", "eliminé", "maktba"])
        
        # Add tier-specific enhancements (contextual, not generic)
        if tier_lower == "bronze":
            # Bronze: Minimal enhancement - just upgrade suggestion
            if is_english:
                base_response += "\n\n💡 Need more details? Silver/Gold/Platinum plans available."
            elif is_darija:
                base_response += "\n\n💡 T7eb plus détails? Plans Silver/Gold/Platinum mawjoudin."
            else:
                base_response += "\n\n💡 Besoin de plus de détails? Plans Silver/Gold/Platinum disponibles."
            
        elif tier_lower == "silver":
            # Silver: Add ONE relevant practical tip based on question
            practical_tip = None
            
            if is_english:
                if "absence" in question_lower:
                    practical_tip = "💡 **Tip**: Take photos of your medical certificates as backup."
                elif "stage" in question_lower or "internship" in question_lower or "convention" in question_lower:
                    practical_tip = "💡 **Tip**: Start your procedures 2-3 months before the desired date."
                elif "exam" in question_lower:
                    practical_tip = "💡 **Tip**: Create a revision schedule 3 weeks in advance."
                elif ("inscription" in question_lower or "registration" in question_lower or ("attestation" in question_lower and "stage" not in question_lower)):
                    practical_tip = "💡 **Tip**: Check that your file is up to date before any request."
                elif "library" in question_lower or "bibliothèque" in question_lower:
                    practical_tip = "💡 **Tip**: Book online to save time."
            elif is_darija:
                if "absence" in question_lower:
                    practical_tip = "💡 **Astuce**: Tsawer certificats médicaux mte3ek comme sauvegarde."
                elif "stage" in question_lower or "convention" in question_lower:
                    practical_tip = "💡 **Astuce**: Abda démarches mte3ek 2-3 chhor 9bal."
                elif "examen" in question_lower:
                    practical_tip = "💡 **Astuce**: A3mel planning révision 3 semaines 9bal."
                elif ("inscription" in question_lower or ("attestation" in question_lower and "stage" not in question_lower)):
                    practical_tip = "💡 **Astuce**: Chof dossier mte3ek à jour 9bal ma tdemandi."
                elif "bibliothèque" in question_lower or "maktba" in question_lower:
                    practical_tip = "💡 **Astuce**: Réservi en ligne bech terbah wa9t."
            else:
                if "absence" in question_lower:
                    practical_tip = "💡 **Astuce**: Photographiez vos certificats médicaux comme sauvegarde."
                elif "stage" in question_lower or "convention" in question_lower:
                    practical_tip = "💡 **Astuce**: Commencez vos démarches 2-3 mois avant la date souhaitée."
                elif "examen" in question_lower:
                    practical_tip = "💡 **Astuce**: Créez un planning de révision 3 semaines avant."
                elif ("inscription" in question_lower or ("attestation" in question_lower and "stage" not in question_lower)):
                    practical_tip = "💡 **Astuce**: Vérifiez que votre dossier est à jour avant toute demande."
                elif "bibliothèque" in question_lower:
                    practical_tip = "💡 **Astuce**: Réservez en ligne pour gagner du temps."
            
            if practical_tip:
                base_response += f"\n\n{practical_tip}"
            
            if is_english:
                base_response += "\n\n✨ More questions? I'm listening!"
            elif is_darija:
                base_response += "\n\n✨ Andek questions okhra? Ena nesmaa!"
            else:
                base_response += "\n\n✨ D'autres questions? Je suis à votre écoute!"
                
        elif tier_lower == "gold":
            # Gold: Expert analysis with comprehensive details
            if is_english:
                base_response += "\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
                base_response += "\n🎓 **DETAILED EXPERT ANALYSIS**"
                base_response += "\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
            else:
                base_response += "\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
                base_response += "\n🎓 **ANALYSE EXPERTE DÉTAILLÉE**"
                base_response += "\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
            
            if "attestation" in question_lower or "inscription" in question_lower:
                base_response += "\n\n📋 **PROCÉDURE COMPLÈTE**:"
                base_response += "\n\n1️⃣ **Documents administratifs**:"
                base_response += "\n   • Demande écrite adressée au service scolarité"
                base_response += "\n   • Copie de la carte d'étudiant"
                base_response += "\n   • Justification du besoin (stage, banque, CNSS, etc.)"
                base_response += "\n\n2️⃣ **Méthodes de demande**:"
                base_response += "\n   ✓ En ligne: Via l'espace étudiant (traitement sous 48h)"
                base_response += "\n   ✓ Sur place: Service scolarité - Bloc B, 2ème étage"
                base_response += "\n   ✓ Par email: scolarite@esprit.tn (joindre justificatif)"
                base_response += "\n\n3️⃣ **Délais de traitement**:"
                base_response += "\n   • Attestation simple: 24-48 heures"
                base_response += "\n   • Attestation avec mentions spéciales: 3-5 jours ouvrables"
                base_response += "\n   • Période de pointe (septembre-octobre): Jusqu'à 7 jours"
                base_response += "\n\n⚠️ **POINTS D'ATTENTION**:"
                base_response += "\n   • Vérifiez que votre dossier administratif est à jour"
                base_response += "\n   • Aucune attestation délivrée en cas de dette financière"
                base_response += "\n   • Conservez une copie numérique de chaque attestation"
                base_response += "\n\n💡 **CONSEIL D'EXPERT**:"
                base_response += "\n   Pour une demande urgente, privilégiez le guichet sur place entre 9h-11h."
                base_response += "\n   Préparez tous vos documents en amont pour éviter les allers-retours."
                base_response += "\n\n📞 **CONTACTS DIRECTS**:"
                base_response += "\n   • Service scolarité: scolarite@esprit.tn"
                base_response += "\n   • Téléphone: +216 71 250 000 (poste 200)"
                base_response += "\n   • Horaires: Lundi-Vendredi 8h30-16h30"
                
            elif "absence" in question_lower or "eliminer" in question_lower or "nti7" in question_lower or "éliminé" in question_lower:
                base_response += "\n\n📊 **RÉGLEMENTATION DES ABSENCES**:"
                base_response += "\n\n🔍 **Seuils autorisés**:"
                base_response += "\n   • Maximum: 3 absences non justifiées par matière/semestre"
                base_response += "\n   • Conséquence: Au-delà = Exclusion automatique de l'examen"
                base_response += "\n   • Rattrapage: Non autorisé en cas d'exclusion pour absence"
                base_response += "\n\n⚕️ **Absences justifiées (conditions strictes)**:"
                base_response += "\n   ✓ Certificat médical ORIGINAL (copies refusées)"
                base_response += "\n   ✓ Délivré par médecin agréé (liste sur espace étudiant)"
                base_response += "\n   ✓ Dépôt OBLIGATOIRE sous 48h maximum (délai strict)"
                base_response += "\n   ✓ Validation par service médical ESPRIT"
                base_response += "\n\n📝 **Procédure de justification**:"
                base_response += "\n   1. Obtenir certificat médical dans les 48h"
                base_response += "\n   2. Scanner le document (garde copie numérique)"
                base_response += "\n   3. Déposer l'original au service scolarité"
                base_response += "\n   4. Remplir formulaire en ligne sur espace étudiant"
                base_response += "\n   5. Attendre confirmation par email (3-5 jours)"
                base_response += "\n\n⚠️ **CAS PARTICULIERS**:"
                base_response += "\n   • Hospitalisation: Certificat + bulletin d'hospitalisation"
                base_response += "\n   • Absence prolongée (>1 semaine): Rendez-vous obligatoire avec directeur études"
                base_response += "\n   • Décès familial: Acte de décès + justificatif lien de parenté"
                base_response += "\n\n💡 **RECOMMANDATIONS EXPERTES**:"
                base_response += "\n   • Photographiez TOUJOURS vos certificats médicaux"
                base_response += "\n   • Activez les notifications SMS pour suivi absences"
                base_response += "\n   • En cas de doute, contactez IMMÉDIATEMENT le service"
                base_response += "\n\n📞 **CONTACTS D'URGENCE**:"
                base_response += "\n   • Service médical: Bloc A, RDC (8h30-16h00)"
                base_response += "\n   • Email absences: absences@esprit.tn"
                base_response += "\n   • Hotline: +216 71 250 000 (poste 123)"
                
            elif "examen" in question_lower:
                base_response += "\n\n📝 **ORGANISATION DES EXAMENS**:"
                base_response += "\n\n🗓️ **Calendrier et planification**:"
                base_response += "\n   • Calendrier publié: 3 semaines avant la session"
                base_response += "\n   • Consultation: Espace étudiant + affichage scolarité"
                base_response += "\n   • Modifications possibles: Jusqu'à 7 jours avant l'examen"
                base_response += "\n\n📋 **Modalités pratiques**:"
                base_response += "\n   • Carte d'étudiant: OBLIGATOIRE (accès refusé sinon)"
                base_response += "\n   • Arrivée: 15 minutes avant le début"
                base_response += "\n   • Retard: Tolérance 15 min max (à la discrétion du surveillant)"
                base_response += "\n   • Matériel autorisé: Vérifié en fonction de la matière"
                base_response += "\n\n🎓 **Préparation optimale**:"
                base_response += "\n   ✓ Révisions: Commencer 2-3 semaines avant"
                base_response += "\n   ✓ Annales: Disponibles sur plateforme e-learning"
                base_response += "\n   ✓ Groupes d'étude: Rejoindre Discord ESPRIT"
                base_response += "\n   ✓ Permanences: Consulter planning enseignants"
                base_response += "\n\n⚠️ **Situations exceptionnelles**:"
                base_response += "\n   • Maladie le jour J: Certificat médical sous 24h + contact immédiat scolarité"
                base_response += "\n   • Chevauchement: Signaler 48h minimum avant"
                base_response += "\n   • Réclamation: Formulaire dans les 48h après résultats"
                base_response += "\n\n💡 **STRATÉGIE DE RÉUSSITE**:"
                base_response += "\n   • Planning de révision structuré par matière"
                base_response += "\n   • Sessions tutorat disponibles (inscription anticipée)"
                base_response += "\n   • Simulations d'examen en conditions réelles"
                base_response += "\n\n📞 **SUPPORT ACADÉMIQUE**:"
                base_response += "\n   • Coordination examens: examens@esprit.tn"
                base_response += "\n   • Permanences enseignants: Voir planning en ligne"
                base_response += "\n   • Soutien pédagogique: Bloc B, 3ème étage"
                
            elif "stage" in question_lower:
                base_response += "\n\n💼 **GUIDE COMPLET DU STAGE**:"
                base_response += "\n\n🎯 **Conditions et durée**:"
                base_response += "\n   • Stage obligatoire: Selon cursus (PFE, stage d'été, etc.)"
                base_response += "\n   • Durée minimale: Variable selon niveau (voir programme)"
                base_response += "\n   • Convention obligatoire: AVANT tout début de stage"
                base_response += "\n\n📋 **Procédure administrative**:"
                base_response += "\n   1. Trouver entreprise d'accueil (2-3 mois d'avance recommandé)"
                base_response += "\n   2. Compléter formulaire demande convention"
                base_response += "\n   3. Validation par responsable stage"
                base_response += "\n   4. Signature tripartite (étudiant-entreprise-école)"
                base_response += "\n   5. Retrait convention signée avant début stage"
                base_response += "\n\n🔍 **Recherche efficace**:"
                base_response += "\n   ✓ Portail carrière ESPRIT: careers.esprit.tn"
                base_response += "\n   ✓ Réseau alumni: +5000 professionnels disponibles"
                base_response += "\n   ✓ Job fairs: 2 événements/an (80+ entreprises)"
                base_response += "\n   ✓ LinkedIn: Groupe ESPRIT Alumni actif"
                base_response += "\n\n📝 **Livrables et évaluation**:"
                base_response += "\n   • Rapport de stage: Selon normes établies"
                base_response += "\n   • Soutenance orale: Devant jury académique"
                base_response += "\n   • Évaluation entreprise: Fiche fournie par école"
                base_response += "\n   • Délai soumission: Respecter calendrier académique"
                base_response += "\n\n💡 **CONSEILS STRATÉGIQUES**:"
                base_response += "\n   • Anticipation: Démarrer recherche 3 mois avant"
                base_response += "\n   • CV optimisé: Atelier gratuit tous les mercredis 14h"
                base_response += "\n   • Préparation entretiens: Simulations sur rendez-vous"
                base_response += "\n   • Mentorat: Demander accompagnement alumni"
                base_response += "\n\n📞 **CONTACTS STAGE**:"
                base_response += "\n   • Service carrière: career@esprit.tn"
                base_response += "\n   • Coordinateur stages: stages@esprit.tn"
                base_response += "\n   • Téléphone: +216 71 250 000 (poste 456)"
                
            elif "bibliothèque" in question_lower or "maktba" in question_lower:
                base_response += "\n\n📚 **SERVICES BIBLIOTHÈQUE ESPRIT**:"
                base_response += "\n\n🕐 **Horaires d'ouverture**:"
                base_response += "\n   • Lundi-Vendredi: 8h30 - 19h00"
                base_response += "\n   • Samedi: 8h30 - 13h00"
                base_response += "\n   • Dimanche et jours fériés: Fermé"
                base_response += "\n   • Périodes examens: Horaires étendus (8h-21h)"
                base_response += "\n\n📖 **Conditions d'emprunt**:"
                base_response += "\n   • Limite: 3 livres maximum simultanément"
                base_response += "\n   • Durée: 2 semaines (renouvelable 1 fois)"
                base_response += "\n   • Renouvellement: Via app mobile ou sur place"
                base_response += "\n   • Réservation: Possible si livre emprunté"
                base_response += "\n\n⚠️ **Pénalités retard**:"
                base_response += "\n   • 1-3 jours: Avertissement simple"
                base_response += "\n   • 4-7 jours: Suspension emprunt 1 semaine"
                base_response += "\n   • >7 jours: Amende + suspension prolongée"
                base_response += "\n   • Livre perdu: Remboursement valeur neuve"
                base_response += "\n\n💻 **Ressources numériques**:"
                base_response += "\n   ✓ Catalogue en ligne: library.esprit.tn"
                base_response += "\n   ✓ E-books: +10,000 titres accessibles 24/7"
                base_response += "\n   ✓ Bases de données: IEEE Xplore, SpringerLink, ACM"
                base_response += "\n   ✓ VPN ESPRIT: Accès externe aux ressources"
                base_response += "\n\n🔍 **Services additionnels**:"
                base_response += "\n   • Espaces de travail: Salles individuelles/groupes"
                base_response += "\n   • Ordinateurs: 20 postes avec logiciels spécialisés"
                base_response += "\n   • Photocopies/Impression: Service payant disponible"
                base_response += "\n   • WiFi: Accès haut débit gratuit"
                base_response += "\n\n💡 **OPTIMISATION D'USAGE**:"
                base_response += "\n   • App mobile: ESPRIT Library (réservation instantanée)"
                base_response += "\n   • Alertes: Activation rappels échéance recommandée"
                base_response += "\n   • Périodes calmes: Matinées 9h-11h (moins de monde)"
                base_response += "\n\n📞 **CONTACT BIBLIOTHÈQUE**:"
                base_response += "\n   • Email: library@esprit.tn"
                base_response += "\n   • Téléphone: +216 71 250 000 (poste 300)"
                base_response += "\n   • Localisation: Bloc C, Rez-de-chaussée"
            else:
                # Generic expert analysis
                base_response += "\n\n🔍 **ANALYSE CONTEXTUELLE**:"
                base_response += "\n   Les informations fournies sont issues de la documentation officielle ESPRIT."
                base_response += "\n   Pour des détails spécifiques à votre situation, je recommande de contacter"
                base_response += "\n   directement le service concerné."
                base_response += "\n\n📞 **CONTACTS PRINCIPAUX**:"
                base_response += "\n   • Accueil général: +216 71 250 000"
                base_response += "\n   • Service scolarité: scolarite@esprit.tn"
                base_response += "\n   • Support étudiant: support@esprit.tn"
            
            base_response += "\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
            base_response += "\n🎓 **SERVICE GOLD**: Questions complémentaires? Expertise disponible 24/7!"
            base_response += "\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
            
        elif tier_lower == "platinum":
            # Platinum: Premium service - PLUS complet que Gold avec procédures détaillées
            if is_english:
                base_response += "\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
                base_response += "\n🏆 **PLATINUM SERVICE - COMPLETE PREMIUM ANALYSIS**"
                base_response += "\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
            else:
                base_response += "\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
                base_response += "\n🏆 **SERVICE PLATINUM - ANALYSE PREMIUM COMPLÈTE**"
                base_response += "\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
            
            if ("stage" in question_lower or "convention" in question_lower) and not "inscription" in question_lower:
                base_response += "\n\n📜 **PROCÉDURE DÉTAILLÉE ÉTAPE PAR ÉTAPE**:"
                base_response += "\n\n① **Préparation initiale** (3 mois avant):"
                base_response += "\n   ✓ Finaliser CV + Lettre motivation (atelier gratuit mercredi 14h)"
                base_response += "\n   ✓ Créer profil LinkedIn optimisé (mots-clés secteur)"
                base_response += "\n   ✓ Identifier 10-15 entreprises cibles"
                base_response += "\n   ✓ Contacter 2-3 alumni via réseau ESPRIT"
                
                base_response += "\n\n② **Recherche active** (2 mois avant):"
                base_response += "\n   ✓ Candidatures via portail careers.esprit.tn (500+ offres)"
                base_response += "\n   ✓ Participation Job Fair ESPRIT (prochain: Mars 2026 - 80+ entreprises)"
                base_response += "\n   ✓ Réseautage actif sur LinkedIn + événements"
                base_response += "\n   ✓ Solliciter recommandations enseignants/alumni"
                
                base_response += "\n\n③ **Formalités administratives** (dès acceptation):"
                base_response += "\n   • Connexion espace étudiant > Section \"Stages\""
                base_response += "\n   • Remplir formulaire détaillé (entreprise + mission)"
                base_response += "\n   • Documents requis: Lettre acceptation entreprise + Fiche descriptive"
                base_response += "\n   • Validation responsable pédagogique (24-48h)"
                base_response += "\n   • Génération automatique convention (3 jours ouvrables)"
                base_response += "\n   • Signature tripartite: Étudiant → Entreprise → ESPRIT"
                base_response += "\n   • Retrait 2 exemplaires signés au service stages"
                
                base_response += "\n\n④ **Pendant le stage**:"
                base_response += "\n   • Tenir journal de bord hebdomadaire"
                base_response += "\n   • Communication régulière avec encadrant académique"
                base_response += "\n   • Collecter ressources/données pour rapport"
                base_response += "\n   • Demander fiche évaluation entreprise (fin de stage)"
                
                base_response += "\n\n⑤ **Après le stage** (3 semaines max):"
                base_response += "\n   • Rédaction rapport selon normes ESPRIT (télécharger template)"
                base_response += "\n   • Soumission: 1 version PDF + 1 version reliée"
                base_response += "\n   • Préparation soutenance orale (20 min + 10 min Q&R)"
                base_response += "\n   • Validation finale par jury académique"
                
                base_response += "\n\n💼 **RESSOURCES EXCLUSIVES PLATINUM**:"
                base_response += "\n\n• **Portail carrière premium**: careers.esprit.tn"
                base_response += "\n  - 500+ offres de stage actives (mise à jour quotidienne)"
                base_response += "\n  - Filtres avancés: secteur/localisation/durée/rémunération"
                base_response += "\n  - Alertes email personnalisées selon profil"
                
                base_response += "\n\n• **Réseau ESPRIT Alumni**:"
                base_response += "\n  - +5000 professionnels dans 50+ entreprises"
                base_response += "\n  - Programme mentorat 1-to-1 (demande via career@esprit.tn)"
                base_response += "\n  - Groupe LinkedIn \"ESPRIT Alumni Network\" (actif)"
                
                base_response += "\n\n• **Ateliers & Coaching**:"
                base_response += "\n  - Atelier CV/Lettre: Mercredis 14h-16h (Bloc D, salle 301)"
                base_response += "\n  - Simulations entretiens: Sur RDV (career@esprit.tn)"
                base_response += "\n  - Préparation tests techniques: Sessions mensuelles"
                base_response += "\n  - Coaching négociation salaire: Individuel sur demande"
                
                base_response += "\n\n• **Événements carrière**:"
                base_response += "\n  - Job Fair ESPRIT: Mars & Octobre (80+ entreprises)"
                base_response += "\n  - Afterwork networking: Mensuel"
                base_response += "\n  - Conférences métier: Bimensuel"
                
                base_response += "\n\n📞 **CONTACTS DIRECTS PRIORITAIRES**:"
                base_response += "\n\n• **Service carrière & stages**:"
                base_response += "\n  - Email prioritaire: career@esprit.tn (réponse <24h)"
                base_response += "\n  - Ligne directe: +216 71 250 000 (poste 456)"
                base_response += "\n  - WhatsApp Business: +216 XX XXX XXX (actif 9h-17h)"
                base_response += "\n  - Bureau physique: Bloc A, 1er étage, bureau A105"
                base_response += "\n  - Horaires: Lun-Ven 8h30-16h30 | Sam 9h-12h (sur RDV)"
                
                base_response += "\n\n• **Coordinateur stages par département**:"
                base_response += "\n  - Génie Logiciel: stages.gl@esprit.tn"
                base_response += "\n  - Réseaux & Sécurité: stages.rs@esprit.tn"
                base_response += "\n  - Business Intelligence: stages.bi@esprit.tn"
                
                base_response += "\n\n🎯 **PLAN D'ACTION RECOMMANDÉ**:"
                base_response += "\n\n✅ **Cette semaine**:"
                base_response += "\n   1. Inscription atelier CV (mercredi 14h)"
                base_response += "\n   2. Mise à jour profil LinkedIn"
                base_response += "\n   3. Création compte portail carrière + alertes"
                
                base_response += "\n\n✅ **Semaine prochaine**:"
                base_response += "\n   1. Candidatures 10-15 offres cibles"
                base_response += "\n   2. Contact 3 alumni de votre secteur"
                base_response += "\n   3. Réservation simulation entretien"
                
                base_response += "\n\n✅ **Dans 2 semaines**:"
                base_response += "\n   1. Suivi candidatures + relances"
                base_response += "\n   2. Préparation entretiens (entreprises contactées)"
                base_response += "\n   3. Dès acceptation: Lancer procédure convention"
                
            elif "absence" in question_lower or "eliminer" in question_lower or "nti7" in question_lower or "éliminé" in question_lower or "elimination" in question_lower:
                if is_english:
                    base_response += "\n\n📜 **COMPLETE ABSENCE PROCEDURE**:"
                    base_response += "\n\n① **Obtaining justification** (<48h MANDATORY):"
                    base_response += "\n   • Consultation with approved doctor (list: myesprit.tn/medecins)"
                    base_response += "\n   • ORIGINAL certificate required (copies refused)"
                    base_response += "\n   • Mandatory mentions: exact dates + doctor's stamp"
                    
                    base_response += "\n\n② **Immediate declaration**:"
                    base_response += "\n   • Scan certificate in high quality (PDF <2MB)"
                    base_response += "\n   • Student portal > Absences > Declare"
                    base_response += "\n   • Upload document + detailed form"
                    base_response += "\n   • Deposit original at medical service (Block A, Ground floor)"
                    
                    base_response += "\n\n③ **Follow-up & validation** (3-5 days):"
                    base_response += "\n   • Verification by ESPRIT medical service"
                    base_response += "\n   • Email + SMS notification (validation/rejection)"
                    base_response += "\n   • If rejected: Explanation + appeal possibility within 48h"
                    
                    base_response += "\n\n📞 **EMERGENCY CONTACTS**:"
                    base_response += "\n   • Medical service: +216 71 250 000 (ext. 123)"
                    base_response += "\n   • Email: absences@esprit.tn (priority response <12h)"
                    base_response += "\n   • Office hours: Mon-Fri 8:30am-4:00pm (Block A, Ground floor)"
                else:
                    base_response += "\n\n📜 **PROCÉDURE COMPLÈTE ABSENCES**:"
                    base_response += "\n\n① **Obtention justificatif** (<48h OBLIGATOIRE):"
                    base_response += "\n   • Consultation médecin agréé (liste: myesprit.tn/medecins)"
                    base_response += "\n   • Certificat ORIGINAL requis (copies refusées)"
                    base_response += "\n   • Mentions obligatoires: dates exactes + cachet médecin"
                    
                    base_response += "\n\n② **Déclaration immédiate**:"
                    base_response += "\n   • Scanner certificat haute qualité (PDF <2MB)"
                    base_response += "\n   • Espace étudiant > Absences > Déclarer"
                    base_response += "\n   • Upload document + formulaire détaillé"
                    base_response += "\n   • Dépôt original au service médical (Bloc A, RDC)"
                    
                    base_response += "\n\n③ **Suivi & validation** (3-5 jours):"
                    base_response += "\n   • Vérification par service médical ESPRIT"
                    base_response += "\n   • Notification email + SMS (validation/rejet)"
                    base_response += "\n   • Si rejet: Explication + possibilité recours 48h"
                    
                    base_response += "\n\n📞 **CONTACTS URGENCE**:"
                    base_response += "\n   • Service médical: +216 71 250 000 (poste 123)"
                    base_response += "\n   • Email: absences@esprit.tn (réponse prioritaire <12h)"
                    base_response += "\n   • Permanence: Lun-Ven 8h30-16h00 (Bloc A, RDC)"
                
            elif "examen" in question_lower:
                base_response += "\n\n📝 **GUIDE COMPLET PRÉPARATION EXAMENS**:"
                base_response += "\n\n📚 **Ressources premium**:"
                base_response += "\n   • E-learning: Annales complètes 5 dernières années + corrections"
                base_response += "\n   • Discord ESPRIT: Groupes étude par matière (actif 24/7)"
                base_response += "\n   • Sessions tutorat: Inscription anticipée via espace étudiant"
                base_response += "\n   • Bibliothèque: Salles révision réservables (horaires étendus période exam)"
                
                base_response += "\n\n📞 **Support prioritaire**:"
                base_response += "\n   • Coordination examens: examens@esprit.tn"
                base_response += "\n   • Soutien pédagogique: Bloc B, 3ème étage"
                base_response += "\n   • Accompagnement psychologique: counseling@esprit.tn (gratuit)"
                
            elif ("inscription" in question_lower or ("attestation" in question_lower and "stage" not in question_lower)):
                base_response += "\n\n📜 **OPTIONS PREMIUM**:"
                base_response += "\n\n• **Méthode 1 - Express en ligne** (recommandé):"
                base_response += "\n   ✓ Espace étudiant > Documents > Attestation inscription"
                base_response += "\n   ✓ Génération instantanée format PDF"
                base_response += "\n   ✓ Valide pour: banque, CNSS, admin (non légalisée)"
                
                base_response += "\n\n• **Méthode 2 - Sur place** (même jour si urgent):"
                base_response += "\n   ✓ Guichet scolarité: Bloc B, 2ème étage"
                base_response += "\n   ✓ Horaire optimal: 9h-11h (moins d'attente)"
                base_response += "\n   ✓ Documents: CIN + carte étudiant"
                base_response += "\n   ✓ Délivrance: 2-4h si dossier à jour"
                
                base_response += "\n\n• **Méthode 3 - Légalisée** (officielle):"
                base_response += "\n   ✓ Demande: scolarite@esprit.tn + justificatif besoin"
                base_response += "\n   ✓ Frais: 10 TND"
                base_response += "\n   ✓ Délai: 5 jours ouvrables"
                base_response += "\n   ✓ Usage: ambassades, équivalences internationales"
                
                base_response += "\n\n📞 **Contact prioritaire**:"
                base_response += "\n   • Email: scolarite@esprit.tn (réponse <24h)"
                base_response += "\n   • Tel: +216 71 250 000 (poste 200)"
                base_response += "\n   • Horaires: Lun-Ven 8h30-16h30"
                
            elif "bibliothèque" in question_lower or "maktba" in question_lower:
                base_response += "\n\n📚 **SERVICES PREMIUM BIBLIOTHÈQUE**:"
                base_response += "\n\n📱 **App mobile ESPRIT Library**:"
                base_response += "\n   • Réservation livres 24h à l'avance"
                base_response += "\n   • Scan ISBN pour disponibilité instantanée"
                base_response += "\n   • Rappels automatiques échéances"
                base_response += "\n   • Historique emprunts & recommandations"
                
                base_response += "\n\n💻 **Accès numérique exclusif**:"
                base_response += "\n   • E-books: +10,000 titres (accès 24/7)"
                base_response += "\n   • IEEE Xplore: Articles recherche complets"
                base_response += "\n   • SpringerLink: Livres & journals scientifiques"
                base_response += "\n   • ACM Digital Library: Publications informatique"
                base_response += "\n   • VPN ESPRIT: Accès externe (guide: vpn.esprit.tn)"
                
                base_response += "\n\n📞 **Contact**:"
                base_response += "\n   • Email: library@esprit.tn"
                base_response += "\n   • Tel: +216 71 250 000 (poste 300)"
            else:
                # Générique mais toujours premium
                base_response += "\n\n📞 **CONTACTS PRIORITAIRES PLATINUM**:"
                base_response += "\n   • Accueil prioritaire: +216 71 250 000"
                base_response += "\n   • Email: support@esprit.tn (réponse <12h)"
                base_response += "\n   • WhatsApp Business: Assistance rapide"
            
            if is_english:
                base_response += "\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
                base_response += "\n⭐ **CONTINUOUS PLATINUM SUPPORT**:"
                base_response += "\n\nYour success is our absolute priority. As a Platinum member, you benefit from privileged access to all our premium services. For any question or need for personalized assistance, our dedicated team remains available 24/7 to support you in your academic and professional journey."
                base_response += "\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
            else:
                base_response += "\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
                base_response += "\n⭐ **ACCOMPAGNEMENT PLATINUM CONTINU**:"
                base_response += "\n\nVotre réussite est notre priorité absolue. En tant que membre Platinum, vous bénéficiez d'un accès privilégié à tous nos services premium. Pour toute question ou besoin d'assistance personnalisée, notre équipe dédiée reste disponible 24/7 pour vous accompagner dans votre parcours académique et professionnel."
                base_response += "\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
        
        return base_response
    
    def _contextualize_answer(self, question: str, base_answer: str) -> str:
        """
        Analyze question context and adapt the answer intelligently.
        
        Examples:
        - "combien d'absences" → direct info
        - "j'ai 4 absences" → "Vous êtes éliminé car limite est 3"
        - "quand commence cours" → direct info
        - "je suis en retard de 20 minutes" → "Vous ne serez pas autorisé (tolérance 15min)"
        """
        import re
        
        question_lower = question.lower()
        
        # DETECT LANGUAGE from question
        is_english = any(word in question_lower for word in [" i ", " have ", " is ", " it ", " my ", " the ", " serious", " absences", " late"])
        is_arabic = any(char in question_lower for char in "أبتثجحخدذرزسشصضطظعغفقكلمنهوي")
        is_darija = any(word in question_lower for word in ["andi", "3andi", "عندي", "kifeh", "kifach", "chneya", "chkoun", "waqteh", "9adeh", "9bal", "nti7", "eliminer", "eliminé", "maktba", "ktob", "retard", "absence"])
        
        # Extract numbers from question
        numbers = re.findall(r'\b\d+\b', question_lower)
        
        # CONTEXT 1: Student mentions number of absences
        if ("absence" in question_lower or "absent" in question_lower or "غياب" in question_lower) and numbers:
            num_absences = int(numbers[0])
            
            # Check if answer mentions the limit
            if "3" in base_answer or "trois" in base_answer.lower():
                if num_absences > 3:
                    if is_english:
                        return f"""⚠️ **CRITICAL SITUATION - ELIMINATION**

You mentioned **{num_absences} absences**. According to ESPRIT regulations:

📋 **Official rule**: {base_answer}

🚫 **Your situation**: With {num_absences} unjustified absences, you **EXCEED the allowed limit** (maximum 3).

⚠️ **Consequence**: You are **ELIMINATED from the final exam** for this subject (grade 0/20).

💡 **Possible solutions**:
• If some absences are justifiable: Provide medical certificates IMMEDIATELY (within 48h)
• Contact urgently the student services: scolarite@esprit.tn
• Meeting with the director of studies for exceptional situation

📞 **Urgent contact**: +216 71 250 000 (ext. 200)"""
                    
                    elif is_arabic:
                        return f"""⚠️ **وضع حرج - إقصاء**

لقد ذكرت **{num_absences} غيابات**. حسب نظام ESPRIT:

📋 **القاعدة الرسمية**: {base_answer}

🚫 **وضعك**: مع {num_absences} غيابات غير مبررة، أنت **تتجاوز الحد المسموح** (الحد الأقصى 3).

⚠️ **النتيجة**: أنت **مُقصى من الامتحان النهائي** لهذه المادة (علامة 0/20).

💡 **الحلول الممكنة**:
• إذا كانت بعض الغيابات قابلة للتبرير: تقديم الشهادات الطبية فوراً (خلال 48 ساعة)
• الاتصال العاجل بإدارة الطلبة: scolarite@esprit.tn
• موعد مع مدير الدراسات للحالات الاستثنائية

📞 **اتصال عاجل**: +216 71 250 000 (رقم داخلي 200)"""
                    
                    elif is_darija:
                        return f"""⚠️ **SITUATION CRITIQUE - TA3TEEL/ÉLIMINATION**

Qolt **{num_absences} absences**. Selon règlement ESPRIT:

📋 **Règle officielle**: {base_answer}

🚫 **Situation mte3ek**: B {num_absences} absences mech justifiées, **T3ADIT EL LIMITE** (maximum 3).

⚠️ **Conséquence**: Rak **TA3TEL mel examen final** mta3 el matière hedhi (note 0/20).

💡 **Chnowa el 7el**:
• Ken baaedh el absences yaslhou: Jib certificats médicaux FISSA (fi 48h)
• Atsel b service scolarité fissa: scolarite@esprit.tn
• Rdv m3a directeur études lel cas exceptionnels

📞 **Contact urgent**: +216 71 250 000 (poste 200)"""
                    
                    else:  # French (default)
                        return f"""⚠️ **SITUATION CRITIQUE - ÉLIMINATION**

Vous avez mentionné **{num_absences} absences**. Selon le règlement ESPRIT:

📋 **Règle officielle**: {base_answer}

🚫 **Votre situation**: Avec {num_absences} absences non justifiées, vous **DÉPASSEZ la limite autorisée** (maximum 3).

⚠️ **Conséquence**: Vous êtes **ÉLIMINÉ de l'examen final** pour cette matière (note 0/20).

💡 **Solutions possibles**:
• Si certaines absences sont justifiables: Fournir certificats médicaux IMMÉDIATEMENT (sous 48h)
• Contacter d'urgence le service scolarité: scolarite@esprit.tn
• Rendez-vous avec le directeur des études pour situation exceptionnelle

📞 **Contact urgent**: +216 71 250 000 (poste 200)"""
                
                elif num_absences == 3:
                    if is_english:
                        return f"""⚠️ **LIMIT SITUATION - WARNING**

You mentioned **{num_absences} absences**. According to ESPRIT regulations:

📋 **Official rule**: {base_answer}

⚠️ **Your situation**: You are **AT THE LIMIT** (3/3 absences used).

🚨 **IMPORTANT**: One more unjustified absence = **AUTOMATIC ELIMINATION** from exam.

💡 **Urgent recommendations**:
• Be extremely vigilant about your attendance
• In case of future absence: Medical certificate MANDATORY within 48h
• Stay in regular contact with your teachers

📞 If questions: scolarite@esprit.tn"""
                    
                    elif is_arabic:
                        return f"""⚠️ **وضع حدي - تحذير**

لقد ذكرت **{num_absences} غيابات**. حسب نظام ESPRIT:

📋 **القاعدة الرسمية**: {base_answer}

⚠️ **وضعك**: أنت **في الحد الأقصى** (3/3 غيابات مستخدمة).

🚨 **مهم**: غياب إضافي واحد غير مبرر = **إقصاء تلقائي** من الامتحان.

💡 **توصيات عاجلة**:
• كن حذراً جداً بشأن حضورك
• في حالة غياب مستقبلي: شهادة طبية إلزامية خلال 48 ساعة
• حافظ على اتصال منتظم مع أساتذتك

📞 إذا كانت لديك أسئلة: scolarite@esprit.tn"""
                    
                    elif is_darija:
                        return f"""⚠️ **SITUATION LIMITE - ATTENTION**

Qolt **{num_absences} absences**. Selon règlement ESPRIT:

📋 **Règle officielle**: {base_answer}

⚠️ **Situation mte3ek**: Rak **FEL LIMITE** (3/3 absences mst3mlin).

🚨 **MOUHEM**: Absence okhra mech justifiée = **TA3TEEL AUTOMATIQUE** mel examen.

💡 **Recommendations 3ajla**:
• Rakkez 3al presence barcha
• Ken tħebb tabsent: Certificat médical OBLIGATOIRE fi 48h
• Habbes contact m3a les profs mte3ek

📞 Ken andek questions: scolarite@esprit.tn"""
                    
                    else:  # French (default)
                        return f"""⚠️ **SITUATION LIMITE - ATTENTION**

Vous avez mentionné **{num_absences} absences**. Selon le règlement ESPRIT:

📋 **Règle officielle**: {base_answer}

⚠️ **Votre situation**: Vous êtes **À LA LIMITE** (3/3 absences utilisées).

🚨 **IMPORTANT**: Une seule absence supplémentaire non justifiée = **ÉLIMINATION AUTOMATIQUE** de l'examen.

💡 **Recommandations urgentes**:
• Soyez extrêmement vigilant sur votre présence
• En cas d'absence future: Certificat médical OBLIGATOIRE sous 48h
• Gardez contact régulier avec vos enseignants

📞 Si questions: scolarite@esprit.tn"""
                
                else:  # num_absences < 3
                    if is_english:
                        return f"""✅ **NORMAL SITUATION**

You mentioned **{num_absences} absence(s)**. According to ESPRIT regulations:

📋 **Official rule**: {base_answer}

✅ **Your situation**: You are **WITHIN THE ALLOWED LIMIT** (remaining absences: {3 - num_absences}).

💡 **Advice**:
• Continue to be assiduous
• Keep your certificates if absences are justified
• In case of future unexpected absence: Medical certificate within 48h"""
                    
                    elif is_arabic:
                        return f"""✅ **وضع عادي**

لقد ذكرت **{num_absences} غياب/غيابات**. حسب نظام ESPRIT:

📋 **القاعدة الرسمية**: {base_answer}

✅ **وضعك**: أنت **ضمن الحد المسموح** (الغيابات المتبقية: {3 - num_absences}).

💡 **نصائح**:
• استمر في الحضور المنتظم
• احتفظ بشهاداتك إذا كانت الغيابات مبررة
• في حالة غياب مفاجئ مستقبلي: شهادة طبية خلال 48 ساعة"""
                    
                    elif is_darija:
                        return f"""✅ **SITUATION NORMALE**

Qolt **{num_absences} absence(s)**. Selon règlement ESPRIT:

📋 **Règle officielle**: {base_answer}

✅ **Situation mte3ek**: Rak **FEL LIMITE EL MAS7OU7A** (absences b9aw: {3 - num_absences}).

💡 **Conseil**:
• Kammel presence régulière
• A7feth certificats mte3ek ken absences justifiés
• Ken tabsent bel mofaje2: Certificat médical fi 48h"""
                    
                    else:  # French (default)
                        return f"""✅ **SITUATION NORMALE**

Vous avez mentionné **{num_absences} absence(s)**. Selon le règlement ESPRIT:

📋 **Règle officielle**: {base_answer}

✅ **Votre situation**: Vous êtes **DANS LA LIMITE AUTORISÉE** (absences restantes: {3 - num_absences}).

💡 **Conseils**:
• Continuez à être assidu
• Conservez vos justificatifs si absences justifiées
• En cas d'absence future imprévue: Certificat médical sous 48h"""
        
        # CONTEXT 2: Student mentions being late (retard)
        if ("retard" in question_lower or "late" in question_lower or "متأخر" in question_lower) and numbers:
            minutes_late = int(numbers[0])
            
            if "15" in base_answer or "quinze" in base_answer.lower():
                if minutes_late > 15:
                    if is_english:
                        return f"""🚫 **EXCESSIVE DELAY**

You mention a delay of **{minutes_late} minutes**. According to ESPRIT regulations:

📋 **Official rule**: {base_answer}

❌ **Your situation**: With {minutes_late} minutes delay, you **EXCEED the tolerance** (maximum 15 minutes).

⚠️ **Consequence**: Access to the room may be **REFUSED** (at supervisor's discretion).

💡 **What to do**:
• Try to enter by explaining the situation (transport, emergency)
• If refused: Contact immediately student services
• This counts as an absence (justification required)

📞 **Contact**: scolarite@esprit.tn"""
                    
                    elif is_arabic:
                        return f"""🚫 **تأخر كبير**

لقد ذكرت تأخراً بـ **{minutes_late} دقيقة**. حسب نظام ESPRIT:

📋 **القاعدة الرسمية**: {base_answer}

❌ **وضعك**: مع {minutes_late} دقيقة تأخير، أنت **تتجاوز التسامح** (الحد الأقصى 15 دقيقة).

⚠️ **النتيجة**: قد يتم **رفض دخولك** للقاعة (حسب تقدير المراقب).

💡 **ماذا تفعل**:
• حاول الدخول مع شرح الوضع (نقل، طوارئ)
• إذا تم الرفض: اتصل فوراً بإدارة الطلبة
• هذا يُحتسب غياباً (يتطلب تبريراً)

📞 **اتصال**: scolarite@esprit.tn"""
                    
                    else:  # French
                        return f"""🚫 **RETARD TROP IMPORTANT**

Vous mentionnez un retard de **{minutes_late} minutes**. Selon le règlement ESPRIT:

📋 **Règle officielle**: {base_answer}

❌ **Votre situation**: Avec {minutes_late} minutes de retard, vous **DÉPASSEZ la tolérance** (maximum 15 minutes).

⚠️ **Conséquence**: L'accès à la salle peut vous être **REFUSÉ** (à la discrétion du surveillant).

💡 **Que faire**:
• Tentez d'entrer en expliquant la situation (transport, urgence)
• Si refus: Contactez immédiatement le service scolarité
• Cela compte comme une absence (justification nécessaire)

📞 **Contact**: scolarite@esprit.tn"""
                
                else:
                    if is_english:
                        return f"""✅ **TOLERATED DELAY**

You mention a delay of **{minutes_late} minutes**. According to ESPRIT regulations:

📋 **Official rule**: {base_answer}

✅ **Your situation**: Your delay is **WITHIN TOLERANCE** (maximum 15 minutes).

💡 **Advice**:
• Present yourself quickly to the supervisor
• Briefly explain the reason if asked
• Avoid repeated delays (bad impression)"""
                    
                    elif is_arabic:
                        return f"""✅ **تأخر مسموح**

لقد ذكرت تأخراً بـ **{minutes_late} دقيقة**. حسب نظام ESPRIT:

📋 **القاعدة الرسمية**: {base_answer}

✅ **وضعك**: تأخرك **ضمن التسامح** (الحد الأقصى 15 دقيقة).

💡 **نصائح**:
• قدم نفسك بسرعة للمراقب
• اشرح السبب باختصار إذا طُلب منك
• تجنب التأخيرات المتكررة (انطباع سيء)"""
                    
                    else:  # French
                        return f"""✅ **RETARD TOLÉRÉ**

Vous mentionnez un retard de **{minutes_late} minutes**. Selon le règlement ESPRIT:

📋 **Règle officielle**: {base_answer}

✅ **Votre situation**: Votre retard est **DANS LA TOLÉRANCE** (maximum 15 minutes).

💡 **Conseils**:
• Présentez-vous rapidement au surveillant
• Expliquez brièvement la raison si demandé
• Évitez les retards répétés (mauvaise impression)"""
        
        # CONTEXT 3: Student mentions exam score/grade
        if ("note" in question_lower or "grade" in question_lower or "score" in question_lower or "got" in question_lower or "j'ai eu" in question_lower or "obtenu" in question_lower or "علامة" in question_lower) and numbers:
            score = float(numbers[0]) if '.' in numbers[0] or ',' in numbers[0] else int(numbers[0])
            
            if "10" in base_answer and ("validation" in base_answer.lower() or "validé" in base_answer.lower()):
                if score < 10:
                    if is_english:
                        return f"""❌ **MODULE NOT VALIDATED**

You mention a grade of **{score}/20**. According to ESPRIT regulations:

📋 **Official rule**: {base_answer}

❌ **Your situation**: With {score}/20, your module is **NOT VALIDATED** (minimum required: 10/20).

📝 **Possible options**:
• Retake session (if available for this module)
• Retake the module next year
• Special regime depending on overall average

💡 **Immediate action**:
• Consult your academic coordinator
• Check retake dates
• Request paper review if significant gap (5 days, 20 TND)

📞 **Contact**: scolarite@esprit.tn"""
                    
                    elif is_arabic:
                        return f"""❌ **الوحدة غير مصادق عليها**

لقد ذكرت علامة **{score}/20**. حسب نظام ESPRIT:

📋 **القاعدة الرسمية**: {base_answer}

❌ **وضعك**: مع {score}/20، وحدتك **غير مصادق عليها** (الحد الأدنى المطلوب: 10/20).

📝 **الخيارات الممكنة**:
• جلسة استدراك (إذا كانت متاحة لهذه الوحدة)
• إعادة الوحدة السنة القادمة
• نظام خاص حسب المعدل العام

💡 **إجراء فوري**:
• استشر منسقك الأكاديمي
• تحقق من مواعيد الاستدراك
• اطلب مراجعة الورقة إذا كان الفارق كبيراً (5 أيام، 20 دينار)

📞 **اتصال**: scolarite@esprit.tn"""
                    
                    else:  # French
                        return f"""❌ **MODULE NON VALIDÉ**

Vous mentionnez une note de **{score}/20**. Selon le règlement ESPRIT:

📋 **Règle officielle**: {base_answer}

❌ **Votre situation**: Avec {score}/20, votre module **N'EST PAS VALIDÉ** (minimum requis: 10/20).

📝 **Options possibles**:
• Session de rattrapage (si disponible pour ce module)
• Redoublement du module l'année suivante
• Régime spécial selon moyenne générale

💡 **Action immédiate**:
• Consultez votre coordinateur pédagogique
• Vérifiez les dates de rattrapage
• Demandez révision de copie si écart important (5 jours, 20 TND)

📞 **Contact**: scolarite@esprit.tn"""
                
                elif score >= 10:
                    if is_english:
                        return f"""✅ **MODULE VALIDATED - CONGRATULATIONS**

You mention a grade of **{score}/20**. According to ESPRIT regulations:

📋 **Official rule**: {base_answer}

✅ **Your situation**: With {score}/20, your module is **VALIDATED**! {'Excellent performance!' if score >= 14 else 'Keep up the good work!'}

💡 **Next steps**:
• Continue this momentum for other modules
• Maintain your overall average ≥ 10/20
• Prepare for next semester"""
                    
                    elif is_arabic:
                        return f"""✅ **الوحدة مصادق عليها - تهانينا**

لقد ذكرت علامة **{score}/20**. حسب نظام ESPRIT:

📋 **القاعدة الرسمية**: {base_answer}

✅ **وضعك**: مع {score}/20، وحدتك **مصادق عليها**! {'أداء ممتاز!' if score >= 14 else 'واصل جهودك!'}

💡 **الخطوات التالية**:
• واصل على هذا المنوال للوحدات الأخرى
• حافظ على معدلك العام ≥ 10/20
• استعد للفصل الدراسي التالي"""
                    
                    else:  # French
                        return f"""✅ **MODULE VALIDÉ - FÉLICITATIONS**

Vous mentionnez une note de **{score}/20**. Selon le règlement ESPRIT:

📋 **Règle officielle**: {base_answer}

✅ **Votre situation**: Avec {score}/20, votre module est **VALIDÉ** ! {'Très bonne performance!' if score >= 14 else 'Continuez vos efforts!'}

💡 **Prochaines étapes**:
• Continuez sur cette lancée pour les autres modules
• Maintenez votre moyenne générale ≥ 10/20
• Préparez-vous pour le semestre suivant"""
        
        # CONTEXT 4: Student mentions duration/délai dépassé
        if ("jours" in question_lower or "days" in question_lower or "semaine" in question_lower or "week" in question_lower or "أيام" in question_lower) and numbers and ("délai" in question_lower or "deadline" in question_lower or "passé" in question_lower or "passed" in question_lower or "late" in question_lower or "مهلة" in question_lower):
            days = int(numbers[0])
            
            if "48" in base_answer or "deux jours" in base_answer.lower() or "two days" in base_answer.lower():
                if days > 2:
                    if is_english:
                        return f"""⚠️ **DEADLINE EXCEEDED - URGENT ACTION**

You mention **{days} days**. According to ESPRIT regulations:

📋 **Official rule**: {base_answer}

❌ **Your situation**: The 48h deadline is **EXCEEDED**.

⚠️ **Consequence**: Your justification risks being **REFUSED**.

💡 **Immediate action**:
• Contact URGENTLY student services
• Explain the circumstances of the delay
• Request exceptional waiver (case-by-case decision)
• Provide ALL supporting documents

📞 **Urgent contact**: scolarite@esprit.tn or +216 71 250 000"""
                    
                    elif is_arabic:
                        return f"""⚠️ **تجاوز المهلة - إجراء عاجل**

لقد ذكرت **{days} أيام**. حسب نظام ESPRIT:

📋 **القاعدة الرسمية**: {base_answer}

❌ **وضعك**: مهلة 48 ساعة **متجاوزة**.

⚠️ **النتيجة**: تبريرك قد يتم **رفضه**.

💡 **إجراء فوري**:
• اتصل فوراً بإدارة الطلبة
• اشرح ظروف التأخير
• اطلب استثناءً خاصاً (قرار حسب الحالة)
• قدم جميع المستندات المبررة

📞 **اتصال عاجل**: scolarite@esprit.tn أو +216 71 250 000"""
                    
                    else:  # French
                        return f"""⚠️ **DÉLAI DÉPASSÉ - ACTION URGENTE**

Vous mentionnez **{days} jours**. Selon le règlement ESPRIT:

📋 **Règle officielle**: {base_answer}

❌ **Votre situation**: Le délai de 48h est **DÉPASSÉ**.

⚠️ **Conséquence**: Votre justification risque d'être **REFUSÉE**.

💡 **Action immédiate**:
• Contactez d'URGENCE le service scolarité
• Expliquez les circonstances du retard
• Demandez dérogation exceptionnelle (décision au cas par cas)
• Fournissez TOUS les documents justificatifs

📞 **Contact urgent**: scolarite@esprit.tn ou +216 71 250 000"""
        
        # CONTEXT 5: Library - student mentions number of books
        if ("livre" in question_lower or "book" in question_lower or "bouquin" in question_lower or "كتاب" in question_lower) and numbers:
            num_books = int(numbers[0])
            
            if "3" in base_answer and ("livre" in base_answer.lower() or "book" in base_answer.lower() or "كتاب" in base_answer):
                if num_books > 3:
                    if is_english:
                        return f"""🚫 **BORROWING LIMIT EXCEEDED**

You mention **{num_books} books**. According to library regulations:

📋 **Official rule**: {base_answer}

❌ **Your situation**: You exceed the allowed limit (maximum 3 books simultaneously).

💡 **Solution**:
• Return {num_books - 3} book(s) before borrowing others
• Or wait until one of your current loans expires
• Use digital resources (unlimited e-books)

📞 **Library**: library@esprit.tn"""
                    
                    elif is_arabic:
                        return f"""🚫 **تجاوز حد الاستعارة**

لقد ذكرت **{num_books} كتب**. حسب نظام المكتبة:

📋 **القاعدة الرسمية**: {base_answer}

❌ **وضعك**: أنت تتجاوز الحد المسموح (الحد الأقصى 3 كتب في نفس الوقت).

💡 **الحل**:
• أرجع {num_books - 3} كتاب/كتب قبل استعارة أخرى
• أو انتظر حتى تنتهي مدة إحدى استعاراتك الحالية
• استخدم الموارد الرقمية (كتب إلكترونية غير محدودة)

📞 **المكتبة**: library@esprit.tn"""
                    
                    else:  # French
                        return f"""🚫 **LIMITE D'EMPRUNT DÉPASSÉE**

Vous mentionnez **{num_books} livres**. Selon le règlement bibliothèque:

📋 **Règle officielle**: {base_answer}

❌ **Votre situation**: Vous dépassez la limite autorisée (maximum 3 livres simultanément).

💡 **Solution**:
• Retournez {num_books - 3} livre(s) avant d'emprunter d'autres
• Ou attendez qu'un de vos emprunts actuels arrive à échéance
• Utilisez les ressources numériques (e-books illimités)

📞 **Bibliothèque**: library@esprit.tn"""
                
                elif num_books <= 3:
                    if is_english:
                        return f"""✅ **BORROWING AUTHORIZED**

You mention **{num_books} book(s)**. According to library regulations:

📋 **Official rule**: {base_answer}

✅ **Your situation**: You are within the limit (maximum 3 books simultaneously).

💡 **Useful reminders**:
• Duration: 2 weeks renewable once
• Delay >7 days = penalties
• Reservation possible if book borrowed"""
                    
                    elif is_arabic:
                        return f"""✅ **الاستعارة مسموحة**

لقد ذكرت **{num_books} كتاب/كتب**. حسب نظام المكتبة:

📋 **القاعدة الرسمية**: {base_answer}

✅ **وضعك**: أنت ضمن الحد المسموح (الحد الأقصى 3 كتب في نفس الوقت).

💡 **تذكيرات مفيدة**:
• المدة: أسبوعان قابلة للتجديد مرة واحدة
• التأخير >7 أيام = عقوبات
• الحجز ممكن إذا كان الكتاب مستعاراً"""
                    
                    else:  # French
                        return f"""✅ **EMPRUNT AUTORISÉ**

Vous mentionnez **{num_books} livre(s)**. Selon le règlement bibliothèque:

📋 **Règle officielle**: {base_answer}

✅ **Votre situation**: Vous êtes dans la limite (maximum 3 livres simultanément).

💡 **Rappels utiles**:
• Durée: 2 semaines renouvelables 1 fois
• Retard >7 jours = pénalités
• Réservation possible si livre emprunté"""
        
        # Default: return original answer if no specific context detected
        return base_answer
    
    def _extract_precise_answer(self, question: str, text: str) -> str:
        """Extract precise answer for specific questions by finding matching Q&A pairs with improved precision."""
        # Split into lines for Q&A format parsing
        lines = text.split('\n')
        
        # Normalize question
        question_lower = question.lower().strip()
        
        # Define stop words
        stop_words = {"comment", "puis-je", "je", "peux", "pouvez", "vous", "le", "la", "les", "un", "une", "des", 
                      "de", "du", "d", "et", "ou", "à", "a", "au", "aux", "est", "sont", "dans", "sur", "pour", 
                      "par", "que", "qui", "quoi", "quand", "où", "avant", "après", "faire", "avoir", "être"}
        
        # Extract all meaningful keywords (length > 3)
        question_words = question_lower.split()
        question_keywords = set()
        for word in question_words:
            cleaned = word.strip('?,!.')
            if cleaned not in stop_words and len(cleaned) > 3:
                question_keywords.add(cleaned)
        
        # Define critical nouns that identify the topic
        critical_nouns = {
            "stage": ["stage", "stages", "internship"],
            "inscription": ["inscription", "inscrit", "inscrire", "enrollment", "register"],
            "attestation": ["attestation", "convention", "certificate"],  # convention = attestation de stage
            "carte": ["carte", "card"],
            "absence": ["absence", "absent", "absences", "eliminer", "eliminé", "elimination"],
            "examen": ["examen", "examens", "épreuve", "exam"],
            "bibliothèque": ["bibliothèque", "maktba", "livre", "library", "book"],
            "certificat": ["certificat", "certificate"],
            "relevé": ["relevé", "transcript"],
            "notes": ["notes", "note", "valider", "valide", "validation", "grade", "passing", "minimum", "minimale"],
            "horaire": ["horaire", "horaires", "heure", "hours", "schedule"],
            "révision": ["révision", "copie", "review", "correction"],
            "bourse": ["bourse", "scholarship", "aide"],
            "diplôme": ["diplôme", "degree", "graduation"]
        }
        
        # Identify which topics are in the question
        question_topics = set()
        for topic, variants in critical_nouns.items():
            for variant in variants:
                if variant in question_lower:
                    question_topics.add(topic)
        
        # Parse Q&A pairs
        qa_pairs = []
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            
            # Found a question
            if line.startswith('Q:') or line.lower().startswith('question:'):
                q_text = line.replace('Q:', '').replace('Question:', '').strip().lower()
                
                # Extract answer (next lines until next Q: or section break)
                answer_lines = []
                j = i + 1
                empty_line_count = 0
                while j < len(lines):
                    next_line = lines[j].strip()
                    
                    # Stop at section break or next question
                    if next_line.startswith('Q:') or next_line.startswith('====') or next_line.lower().startswith('question:'):
                        break
                    
                    # Count empty lines
                    if not next_line:
                        empty_line_count += 1
                        # Stop if we have 2+ consecutive empty lines (end of answer)
                        if empty_line_count >= 2:
                            break
                        j += 1
                        continue
                    else:
                        empty_line_count = 0
                    
                    answer_lines.append(next_line)
                    j += 1
                
                if answer_lines:
                    # Clean answer
                    full_answer = ' '.join(answer_lines)
                    full_answer = full_answer.replace('R:', '').replace('r:', '').strip()
                    
                    qa_pairs.append({
                        'question': q_text,
                        'answer': full_answer,
                        'line': i
                    })
                
                i = j
            else:
                i += 1
        
        # Score each Q&A pair
        best_match = None
        best_score = 0
        
        for qa in qa_pairs:
            doc_q = qa['question']
            score = 0
            
            # Check if all identified topics match
            topics_matched = 0
            for topic in question_topics:
                variants = critical_nouns.get(topic, [topic])
                if any(variant in doc_q for variant in variants):
                    topics_matched += 1
                    score += 20  # High score for topic match
            
            # Only consider if at least one main topic matches
            if topics_matched == 0:
                continue
            
            # Bonus if ALL topics match
            if topics_matched == len(question_topics) and len(question_topics) > 1:
                score += 30
            
            # Check keyword overlap
            doc_words = set(doc_q.split()) - stop_words
            common = question_keywords & doc_words
            score += len(common) * 3
            
            # Check for multi-word phrase matches
            for i in range(len(question_words) - 1):
                phrase = f"{question_words[i]} {question_words[i+1]}"
                if len(phrase) > 8 and phrase in doc_q:
                    score += 10
            
            if score > best_score:
                best_score = score
                best_match = qa
        
        # Return best match if score is high enough
        if best_match and best_score >= 20:
            return best_match['answer']
        
        # Fallback to keyword-based extraction
        return self._extract_relevant_text(question, text, max_length=500)
    
    def _get_french_intro(self, question: str) -> str:
        """Generate contextual French introduction based on question."""
        if any(word in question for word in ["examen", "examens", "épreuve", "test"]):
            return "📝 Concernant les examens à ESPRIT:"
        elif any(word in question for word in ["bibliothèque", "livre", "emprunt"]):
            return "📚 À propos de la bibliothèque:"
        elif any(word in question for word in ["horaire", "heure", "ouverture"]):
            return "🕐 Voici les horaires:"
        elif any(word in question for word in ["inscription", "réinscription", "s'inscrire"]):
            return "📋 Pour l'inscription:"
        elif any(word in question for word in ["absence", "retard", "sanction"]):
            return "⚠️ Concernant les absences:"
        elif any(word in question for word in ["cantine", "restaurant", "repas", "manger"]):
            return "🍽️ À propos de la cantine:"
        elif any(word in question for word in ["règlement", "règle", "discipline"]):
            return "📜 D'après le règlement intérieur:"
        else:
            return "Voici les informations trouvées dans la documentation ESPRIT:"
    
    def _get_arabic_intro(self, question: str) -> str:
        """Generate contextual Arabic introduction based on question."""
        if any(word in question for word in ["امتحان", "اختبار", "فحص"]):
            return "📝 بخصوص الامتحانات في ESPRIT:"
        elif any(word in question for word in ["مكتبة", "كتاب", "استعارة"]):
            return "📚 حول المكتبة:"
        elif any(word in question for word in ["ساعات", "وقت", "موعد"]):
            return "🕐 إليك الأوقات:"
        elif any(word in question for word in ["تسجيل", "اشتراك"]):
            return "📋 للتسجيل:"
        else:
            return "إليك المعلومات من وثائق ESPRIT:"
    
    def _get_darija_intro(self, question: str) -> str:
        """Generate contextual Darija introduction based on question."""
        if any(word in question for word in ["examen", "examenet", "n7adher", "imti7an"]):
            return "📝 3la khatrek el examenet fi ESPRIT:"
        elif any(word in question for word in ["maktba", "bibliothèque", "ktob"]):
            return "📚 3la khatrek el maktba:"
        elif any(word in question for word in ["horaire", "wa9t", "wa9tech", "sa3a"]):
            return "🕐 Haw el horaires:"
        elif any(word in question for word in ["inscription", "nrodlou", "compte"]):
            return "📋 Bech trodlou compte:"
        elif any(word in question for word in ["ghyeba", "absence", "absent"]):
            return "⚠️ 3la khatrek el ghyebet:"
        elif any(word in question for word in ["cantine", "mekla", "repas"]):
            return "🍽️ 3la khatrek el cantine:"
        elif any(word in question for word in ["carte", "khsart"]):
            return "💳 3la khatrek el carte:"
        else:
            return "Haw el ma3loumet mel documentation mta3 ESPRIT:"
    
    def _extract_relevant_text(self, question: str, text: str, max_length: int = 500) -> str:
        """Extract most relevant portion of text based on question keywords."""
        # Split text into sentences
        sentences = text.replace('\n', ' ').split('.')
        sentences = [s.strip() for s in sentences if s.strip()]
        
        # Extract key words from question (including numbers)
        question_lower = question.lower()
        question_words = set(question_lower.split())
        stop_words = {"le", "la", "les", "un", "une", "des", "de", "du", "et", "ou", "à", "a", "est", "sont", "dans", "sur", "pour", "par", "que", "qui", "quoi", "comment", "combien", "quand", "avant", "après"}
        keywords = question_words - stop_words
        
        # Special handling for specific question types
        if "absence" in question_lower or "absent" in question_lower:
            keywords.add("absence")
            keywords.add("absences")
            keywords.add("absent")
        if "examen" in question_lower or "exam" in question_lower:
            keywords.add("examen")
            keywords.add("examens")
            keywords.add("épreuve")
        if "bibliothèque" in question_lower or "livre" in question_lower:
            keywords.add("bibliothèque")
            keywords.add("livre")
            keywords.add("emprunt")
        if "cantine" in question_lower or "repas" in question_lower:
            keywords.add("cantine")
            keywords.add("cafétéria")
            keywords.add("repas")
        
        if not keywords:
            # If no keywords, return first part
            result = '. '.join(sentences[:3])
            return result[:max_length] + ("..." if len(result) > max_length else "")
        
        # Score sentences by keyword matches (with exact and partial matching)
        scored_sentences = []
        for sentence in sentences:
            sentence_lower = sentence.lower()
            score = 0
            
            # Exact keyword matches
            for keyword in keywords:
                if keyword in sentence_lower:
                    score += 2
            
            # Bonus for question-specific terms appearing together
            if "absence" in question_lower and ("absence" in sentence_lower or "absent" in sentence_lower):
                score += 5
            if "examen" in question_lower and ("examen" in sentence_lower or "exam" in sentence_lower):
                score += 5
            if "bibliothèque" in question_lower and "bibliothèque" in sentence_lower:
                score += 5
            
            if score > 0:
                scored_sentences.append((score, sentence))
        
        if scored_sentences:
            # Sort by score and take top sentences
            scored_sentences.sort(reverse=True, key=lambda x: x[0])
            
            # Take top 3-5 most relevant sentences
            top_sentences = [s[1] for s in scored_sentences[:5]]
            result = '. '.join(top_sentences)
            
            if len(result) > max_length:
                # Try with fewer sentences if too long
                result = '. '.join(top_sentences[:3])
            
            return result[:max_length] + ("..." if len(result) > max_length else "")
        
        # Fallback to first sentences
        result = '. '.join(sentences[:3])
        return result[:max_length] + ("..." if len(result) > max_length else "")
    
    def _get_tier_instruction(self, tier: str, style: str) -> str:
        """Get tier-specific instruction for response style."""
        instructions = {
            "bronze": """━━━ NIVEAU BRONZE: RÉPONSE DIRECTE ━━━

FORMAT REQUIS:
• Longueur: 2-4 phrases courtes et percutantes
• Information: L'ESSENTIEL uniquement - réponse directe à la question
• Structure: Question → Réponse immédiate → Source
• Ton: Professionnel mais concis
• Émojis: 1 maximum (📌 ou ✅)

EXEMPLE DE STRUCTURE:
"📌 [Réponse directe en 1 phrase]
[Précision complémentaire en 1 phrase si critique]
📚 Source: [Source 1]"

PAS DE:
❌ Développements longs
❌ Explications détaillées
❌ Multiples sections
❌ Conseils personnalisés""",
            
            "silver": """━━━ NIVEAU SILVER: RÉPONSE STRUCTURÉE ━━━

FORMAT REQUIS:
• Longueur: 5-8 phrases bien organisées
• Information: Réponse principale + contexte important + 1 exemple pratique
• Structure claire:
  1. Introduction contextuelle (1 phrase)
  2. Réponse détaillée (2-3 phrases avec points clés)
  3. Exemple concret ou cas d'usage
  4. Source citée
• Ton: Professionnel et pédagogique
• Émojis: 2-3 pour structurer (📋 ✅ 💡)

EXEMPLE DE STRUCTURE:
"📋 [Introduction contextuelle]

✅ Information principale:
• Point clé 1: [détail]
• Point clé 2: [détail]

💡 Exemple pratique: [situation concrète]

📚 Source: [Source 1]"

INCLURE:
✓ Points clés numérotés ou à puces
✓ Un conseil pratique pertinent
✓ Clarté et accessibilité""",
            
            "gold": """━━━ NIVEAU GOLD: ANALYSE EXPERTE ━━━

FORMAT REQUIS:
• Longueur: 10-15 phrases - analyse complète et approfondie
• Information: Réponse exhaustive + contexte + conditions + implications + contacts
• Structure experte:
  1. Introduction professionnelle et contextualisation
  2. Analyse détaillée de la réponse principale (3-4 points)
  3. Conditions, exceptions et cas particuliers
  4. Implications pratiques et recommandations
  5. Contacts ou ressources spécifiques
  6. Sources multiples citées
• Ton: Expert académique accessible
• Émojis: 4-5 pour organisation visuelle (📌 🔍 ⚠️ ✅ 📞)

EXEMPLE DE STRUCTURE:
"🎓 [Introduction experte contextualisée]

📋 RÉPONSE DÉTAILLÉE:
• Point principal: [analyse approfondie]
• Conditions importantes: [précisions]
• Cas particuliers: [exceptions ou variations]

⚠️ POINTS D'ATTENTION:
• [Avertissement ou nuance importante]
• [Conséquence à considérer]

💡 RECOMMANDATION EXPERTE:
[Conseil personnalisé basé sur l'analyse]

📞 CONTACT UTILE:
• Service concerné: [nom + email ou tél]

📚 Sources: [Source 1], [Source 2]"

INCLURE OBLIGATOIREMENT:
✓ Vision experte et analyse approfondie
✓ Anticipation des questions de suivi
✓ Au moins 1 contact direct pertinent
✓ Nuances et cas particuliers""",
            
            "platinum": """━━━ NIVEAU PLATINUM: SERVICE PREMIUM PERSONNALISÉ ━━━

FORMAT REQUIS:
• Longueur: 15-25 phrases - réponse exhaustive et sur-mesure
• Information: Analyse complète + recommandations proactives + ressources exclusives + accompagnement
• Structure premium:
  1. Accueil personnalisé et compréhension de la situation
  2. Analyse exhaustive multi-angles (3-5 sections)
  3. Réponse principale avec tous les détails
  4. Conditions, exceptions, alternatives, implications
  5. Recommandations personnalisées proactives
  6. Ressources exclusives et outils pratiques
  7. Contacts directs multiples (emails + téléphones + bureaux)
  8. Actions concrètes suggérées
  9. Accompagnement de suivi proposé
• Ton: Expert-conseil avec touche humaine et personnalisée
• Émojis: 6-8 pour navigation intuitive (🏆 📋 🎯 💡 ⭐ 📞 💼 🔑)

EXEMPLE DE STRUCTURE:
"🏆 ANALYSE PREMIUM PERSONNALISÉE

[Accueil personnalisé et reconnaissance du besoin]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 RÉPONSE COMPLÈTE:
• Information principale: [analyse détaillée exhaustive]
• Contexte institutionnel: [background complet]
• Conditions et modalités: [toutes les précisions]
• Cas particuliers et exceptions: [situations spécifiques]

🎯 IMPLICATIONS ET CONSIDÉRATIONS:
• Impact immédiat: [ce que cela signifie pour l'étudiant]
• Perspectives à moyen terme: [évolutions possibles]
• Alternatives disponibles: [autres options le cas échéant]

💡 RECOMMANDATIONS PERSONNALISÉES:
1. Action prioritaire: [conseil immédiat]
2. Préparation optimale: [ce qu'il faut anticiper]
3. Meilleures pratiques: [expertise terrain]

🔑 RESSOURCES EXCLUSIVES:
• Plateforme: [lien ou nom de l'outil]
• Documentation: [guides disponibles]
• Services additionnels: [ressources premium]

📞 CONTACTS DIRECTS:
• Service principal: [nom du service]
  - Email: [adresse@esprit.tn]
  - Téléphone: [+216 XX XXX XXX (poste XXX)]
  - Bureau: [Bloc X, étage X, bureau XXX]
  - Horaires: [disponibilité]
• Contact alternatif: [backup contact]

🎯 PLAN D'ACTION SUGGÉRÉ:
✓ Étape 1: [action immédiate]
✓ Étape 2: [action à court terme]
✓ Étape 3: [suivi recommandé]

📚 Sources documentaires: [Source 1], [Source 2], [Source 3]

⭐ ACCOMPAGNEMENT PREMIUM:
[Message personnalisé d'encouragement et proposition d'aide continue]"

INCLURE OBLIGATOIREMENT:
✓ Analyse exhaustive multi-dimensionnelle
✓ Minimum 2 contacts directs avec coordonnées complètes
✓ Ressources et outils concrets
✓ Plan d'action étape par étape
✓ Touche humaine et personnalisée
✓ Anticipation proactive des besoins futurs"""
        }
        return instructions.get(tier.lower(), instructions["bronze"])
    
    def _enhance_formatting(self, answer: str, tier: str, question: str = "") -> str:
        """
        Enhance answer formatting based on tier with different levels of intelligence.
        
        Args:
            answer: Raw answer text
            tier: Subscription tier
            question: Original question for context
            
        Returns:
            Enhanced formatted answer
        """
        tier_lower = tier.lower()
        question_lower = question.lower()
        
        # Bronze: Concis avec appel à upgrade subtil
        if tier_lower == "bronze":
            if not any(phrase in answer.lower() for phrase in ["upgrade", "silver", "gold"]):
                answer += "\n\n💡 Besoin de plus de détails? Plans Silver/Gold/Platinum disponibles."
            return answer
        
        # Silver: Conseil pratique contextuel
        elif tier_lower == "silver":
            practical_tips = []
            
            if "absence" in question_lower:
                practical_tips.append("💡 **Astuce pratique**: Photographiez vos certificats médicaux comme backup.")
            elif "examen" in question_lower:
                practical_tips.append("💡 **Astuce pratique**: Créez un planning de révision 3 semaines avant les examens.")
            elif "bibliothèque" in question_lower or "maktba" in question_lower:
                practical_tips.append("💡 **Astuce pratique**: Réservez en ligne pour éviter les files d'attente.")
            elif "stage" in question_lower:
                practical_tips.append("💡 **Astuce pratique**: Préparez votre CV dès le début du semestre.")
            elif "inscription" in question_lower or "réinscription" in question_lower:
                practical_tips.append("💡 **Astuce pratique**: Préparez tous vos documents avant la période d'inscription.")
            
            if practical_tips and not any(tip.lower() in answer.lower() for tip in ["astuce", "conseil pratique"]):
                answer += "\n\n" + "\n".join(practical_tips)
            
            if not any(phrase in answer.lower() for phrase in ["questions", "à votre écoute"]):
                answer += "\n\n✨ D'autres questions? Je suis à votre écoute!"
            
            return answer
        
        # Gold: Expertise + contacts pertinents
        elif tier_lower == "gold":
            expert_additions = []
            
            # Analyse contextuelle intelligente
            if "absence" in question_lower:
                if "certificat" not in answer.lower():
                    expert_additions.append("\n📌 **Analyse experte**:")
                    expert_additions.append("• Certificat médical: OBLIGATOIRE sous 48h (original, pas de copie)")
                    expert_additions.append("• Conservation recommandée: Scannez et gardez copies numériques")
                if "contact" not in answer.lower():
                    expert_additions.append("\n📞 **Contact direct**: Service scolarité - scolarite@esprit.tn")
                    
            elif "examen" in question_lower:
                if "préparation" not in answer.lower() and "révision" not in answer.lower():
                    expert_additions.append("\n📌 **Stratégie de réussite**:")
                    expert_additions.append("• Planification: Minimum 2-3 semaines de révisions structurées")
                    expert_additions.append("• Ressources: Annales disponibles sur plateforme e-learning")
                if "contact" not in answer.lower():
                    expert_additions.append("\n📞 **Support académique**: Permanence enseignants (consultez planning)")
                    
            elif "stage" in question_lower:
                if "entreprise" not in answer.lower() and "recherche" not in answer.lower():
                    expert_additions.append("\n📌 **Conseil stratégique**:")
                    expert_additions.append("• Timing optimal: Commencer 3 mois avant la date souhaitée")
                    expert_additions.append("• Réseau: Exploitez les connexions alumni ESPRIT")
                if "portail" not in answer.lower():
                    expert_additions.append("\n💼 **Ressource clé**: Portail carrière ESPRIT (500+ offres actives)")
                    
            elif "bibliothèque" in question_lower or "maktba" in question_lower:
                if "horaire" not in answer.lower():
                    expert_additions.append("\n📌 **Informations utiles**:")
                    expert_additions.append("• Emprunt: Maximum 3 livres pendant 2 semaines")
                    expert_additions.append("• Pénalités: Retard de plus de 7 jours sanctionné")
                if "ressource" not in answer.lower():
                    expert_additions.append("\n💻 **Accès numérique**: Bases IEEE Xplore, SpringerLink (via VPN ESPRIT)")
            
            if expert_additions:
                answer += "\n" + "\n".join(expert_additions)
            
            if not any(phrase in answer.lower() for phrase in ["gold", "expert", "à votre écoute"]):
                answer += "\n\n🎓 **Service Gold**: Questions complémentaires? Expertise disponible 24/7!"
            
            return answer
        
        # Platinum: Service premium complet avec accompagnement personnalisé
        elif tier_lower == "platinum":
            premium_sections = []
            
            # Section contacts directs (si pas déjà présent)
            if "contact" not in answer.lower() or answer.lower().count("contact") < 2:
                contacts_section = ["\n🏆 **CONTACTS DIRECTS PREMIUM**:"]
                
                if "absence" in question_lower:
                    contacts_section.extend([
                        "• **Service médical**: Bloc A, RDC",
                        "  - Email: service.medical@esprit.tn",
                        "  - Tél: +216 71 250 000 (poste 123)",
                        "  - Horaires: Lun-Ven 8h30-16h30",
                        "• **Service scolarité (absences)**: absences@esprit.tn"
                    ])
                elif "examen" in question_lower:
                    contacts_section.extend([
                        "• **Coordination examens**: examens@esprit.tn",
                        "• **Support pédagogique**: Bloc B, 3ème étage",
                        "  - Permanences enseignants: Consultez planning en ligne",
                        "• **Soutien psychologique**: counseling@esprit.tn (gratuit)"
                    ])
                elif "stage" in question_lower:
                    contacts_section.extend([
                        "• **Service carrière**: career@esprit.tn",
                        "• **Coordinateur stages**: stages@esprit.tn",
                        "  - Tél: +216 71 250 000 (poste 456)",
                        "  - Bureau: Bloc C, 1er étage",
                        "• **Relations entreprises**: partnerships@esprit.tn"
                    ])
                elif "bibliothèque" in question_lower or "maktba" in question_lower:
                    contacts_section.extend([
                        "• **Bibliothèque centrale**: library@esprit.tn",
                        "• **Support technique (accès numérique)**: it.support@esprit.tn",
                        "• **Prêt entre bibliothèques**: interlibrary@esprit.tn"
                    ])
                else:
                    contacts_section.extend([
                        "• **Accueil général**: +216 71 250 000",
                        "• **Scolarité**: scolarite@esprit.tn",
                        "• **Support étudiant**: support@esprit.tn"
                    ])
                
                premium_sections.append("\n".join(contacts_section))
            
            # Section ressources exclusives
            if "ressource" not in answer.lower() and "plateforme" not in answer.lower():
                resources_section = ["\n🔑 **RESSOURCES EXCLUSIVES**:"]
                
                if "examen" in question_lower:
                    resources_section.extend([
                        "• **E-learning ESPRIT**: Annales complètes + corrections détaillées",
                        "• **Groupes d'étude**: Discord ESPRIT - Channels par matière (actif 24/7)",
                        "• **Tutorat gratuit**: Inscription via espace étudiant"
                    ])
                elif "stage" in question_lower:
                    resources_section.extend([
                        "• **Portail carrière**: careers.esprit.tn (Base de 500+ offres actives)",
                        "• **Job Fair ESPRIT**: Prochain événement Mars 2026 - 80+ entreprises",
                        "• **Ateliers CV/Entretiens**: Tous les mercredis 14h (Bloc D, salle 301)",
                        "• **Réseau Alumni**: +5000 professionnels - Mentorat disponible"
                    ])
                elif "bibliothèque" in question_lower or "maktba" in question_lower:
                    resources_section.extend([
                        "• **App mobile**: ESPRIT Library (iOS/Android) - Réservation instantanée",
                        "• **E-books**: Catalogue de +10,000 titres numériques",
                        "• **Bases scientifiques**: IEEE Xplore, SpringerLink, ACM Digital Library",
                        "• **VPN ESPRIT**: Accès externe aux ressources (guide: vpn.esprit.tn)"
                    ])
                elif "absence" in question_lower:
                    resources_section.extend([
                        "• **Portail étudiant**: Suivi temps réel de vos absences",
                        "• **Formulaires en ligne**: Déclaration d'absence digitale",
                        "• **Notifications SMS**: Alertes automatiques (activation recommandée)"
                    ])
                else:
                    resources_section.extend([
                        "• **Espace étudiant**: myesprit.tn - Hub central de services",
                        "• **App mobile ESPRIT**: Disponible iOS/Android",
                        "• **FAQ interactive**: faq.esprit.tn - Base de connaissances complète"
                    ])
                
                premium_sections.append("\n".join(resources_section))
            
            # Plan d'action personnalisé
            if "étape" not in answer.lower() and "action" not in answer.lower():
                action_plan = ["\n🎯 **PLAN D'ACTION RECOMMANDÉ**:"]
                
                if "absence" in question_lower:
                    action_plan.extend([
                        "✓ **Immédiat**: Obtenir certificat médical sous 48h max",
                        "✓ **Court terme**: Scanner + soumettre via portail étudiant",
                        "✓ **Suivi**: Vérifier validation dans les 5 jours ouvrables"
                    ])
                elif "examen" in question_lower:
                    action_plan.extend([
                        "✓ **3 semaines avant**: Créer planning de révisions détaillé",
                        "✓ **2 semaines avant**: Rejoindre groupe d'étude + consulter annales",
                        "✓ **1 semaine avant**: Session tutorat + révisions intensives",
                        "✓ **Veille examen**: Repos optimal + vérification matériel"
                    ])
                elif "stage" in question_lower:
                    action_plan.extend([
                        "✓ **Étape 1**: Finaliser CV + Lettre motivation (atelier mercredi)",
                        "✓ **Étape 2**: S'inscrire portail carrière + activer alertes",
                        "✓ **Étape 3**: Contacter 2-3 alumni via réseau ESPRIT",
                        "✓ **Étape 4**: Candidater 10-15 offres ciblées/semaine"
                    ])
                elif "inscription" in question_lower:
                    action_plan.extend([
                        "✓ **Préparation**: Rassembler tous documents requis",
                        "✓ **Inscription**: Se connecter dès ouverture du portail",
                        "✓ **Validation**: Vérifier confirmation par email sous 48h"
                    ])
                
                if len(action_plan) > 1:
                    premium_sections.append("\n".join(action_plan))
            
            # Ajouter toutes les sections premium
            if premium_sections:
                answer += "\n" + "\n".join(premium_sections)
            
            # Message d'accompagnement personnalisé
            if not any(phrase in answer.lower() for phrase in ["accompagnement", "premium", "je suis là"]):
                answer += "\n\n⭐ **ACCOMPAGNEMENT PREMIUM CONTINU**:"
                answer += "\nVotre réussite est ma priorité! Pour toute question complémentaire ou besoin d'assistance personnalisée, je reste disponible 24/7 pour vous accompagner dans votre parcours académique ESPRIT."
            
            return answer
        
        return answer
    
    def _extract_sources(
        self,
        answer: str,
        contexts: List[Dict[str, Any]]
    ) -> List[Dict[str, str]]:
        """
        Extract source references from answer.
        
        Args:
            answer: Generated answer
            contexts: Context documents
            
        Returns:
            List of source dictionaries
        """
        sources = []
        
        for i, ctx in enumerate(contexts, 1):
            if f"[Source {i}" in answer or f"Source {i}" in answer:
                doc = ctx.get("document", {})
                metadata = doc.get("metadata", {})
                
                sources.append({
                    "id": i,
                    "filename": metadata.get("filename", "Unknown"),
                    "source": metadata.get("source", ""),
                    "chunk_id": metadata.get("chunk_id", 0)
                })
        
        return sources
    
    def _estimate_confidence(self, contexts: List[Dict[str, Any]]) -> float:
        """
        Estimate confidence based on retrieval scores.
        
        Args:
            contexts: Retrieved contexts with scores
            
        Returns:
            Confidence score (0-1)
        """
        if not contexts:
            return 0.0
        
        # Use rerank score if available, otherwise use retrieval score
        top_score = contexts[0].get("rerank_score", contexts[0].get("score", 0))
        
        # Normalize to 0-1 range (assuming scores are typically 0-10)
        confidence = min(top_score / 10.0, 1.0)
        
        return round(confidence, 2)
    
    def should_abstain(self, confidence: float, threshold: float = 0.3) -> bool:
        """
        Determine if the system should abstain from answering.
        
        Args:
            confidence: Confidence score
            threshold: Minimum confidence threshold
            
        Returns:
            True if should abstain
        """
        return confidence < threshold

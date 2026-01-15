# 🐳 Docker Deployment Guide

## 🚀 Quick Start

### Prérequis
- Docker 20.10+
- Docker Compose 2.0+

### Lancement Rapide

1. **Configurer les variables d'environnement**

```bash
# Copier le fichier d'exemple
cp .env.example .env

# Éditer .env avec votre clé OpenAI
nano .env
```

2. **Lancer les services**

```bash
# Build et démarrage
docker-compose up --build

# Ou en arrière-plan
docker-compose up -d --build
```

3. **Accéder à l'application**

- **Frontend** : http://localhost:3000
- **Backend API** : http://localhost:8000
- **API Docs** : http://localhost:8000/docs

## 📦 Services

### Backend (FastAPI)
- **Image** : python:3.12-slim
- **Port** : 8000
- **Health Check** : GET /
- **Variables d'environnement** :
  - `OPENAI_API_KEY` : Clé API OpenAI
  - `USE_LOCAL_LLM` : true/false (utiliser Ollama local)
  - `LLM_MODEL` : Modèle à utiliser

### Frontend (React)
- **Image** : node:22-alpine (multi-stage build)
- **Port** : 3000
- **Build** : Production optimisée avec Vite
- **Serveur** : serve (static file server)

## 🔧 Commandes Docker

### Démarrage
```bash
# Démarrer tous les services
docker-compose up

# Démarrer en arrière-plan
docker-compose up -d

# Rebuild et démarrer
docker-compose up --build
```

### Arrêt
```bash
# Arrêter les services
docker-compose down

# Arrêter et supprimer les volumes
docker-compose down -v
```

### Logs
```bash
# Voir tous les logs
docker-compose logs

# Suivre les logs en temps réel
docker-compose logs -f

# Logs d'un service spécifique
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Rebuild
```bash
# Rebuild un service spécifique
docker-compose build backend
docker-compose build frontend

# Rebuild sans cache
docker-compose build --no-cache
```

### Exécution de commandes
```bash
# Exécuter une commande dans le backend
docker-compose exec backend python -c "print('Hello')"

# Ouvrir un shell dans le backend
docker-compose exec backend /bin/bash

# Ouvrir un shell dans le frontend
docker-compose exec frontend /bin/sh
```

## 🏗️ Architecture Docker

```
┌─────────────────────────────────────────────────────────┐
│                    Docker Network                        │
│                  (honeypot-network)                      │
│                                                          │
│  ┌──────────────────┐         ┌──────────────────┐     │
│  │    Frontend      │         │     Backend      │     │
│  │   (Node 22)      │────────▶│  (Python 3.12)   │     │
│  │   Port: 3000     │         │   Port: 8000     │     │
│  └──────────────────┘         └──────────────────┘     │
│                                                          │
└─────────────────────────────────────────────────────────┘
         │                              │
         │                              │
    localhost:3000              localhost:8000
```

## 🔐 Configuration

### Variables d'Environnement

Créez un fichier `.env` à la racine du projet :

```env
# OpenAI Configuration
OPENAI_API_KEY=sk-your-api-key-here

# LLM Configuration
USE_LOCAL_LLM=false
LLM_MODEL=gpt-3.5-turbo
```

### CORS

Le backend est configuré pour accepter les requêtes du frontend :
- `http://localhost:3000` (Docker)
- `http://localhost:5173` (Dev local)

## 🐛 Dépannage

### Les services ne démarrent pas

1. Vérifier les logs :
```bash
docker-compose logs
```

2. Vérifier que les ports ne sont pas déjà utilisés :
```bash
lsof -i :8000
lsof -i :3000
```

3. Rebuild sans cache :
```bash
docker-compose down
docker-compose build --no-cache
docker-compose up
```

### Le frontend ne peut pas contacter le backend

1. Vérifier que le backend est accessible :
```bash
curl http://localhost:8000/
```

2. Vérifier les logs du backend :
```bash
docker-compose logs backend
```

3. Vérifier la configuration CORS dans `backend/main.py`

### Erreur OpenAI API

1. Vérifier que `OPENAI_API_KEY` est défini dans `.env`
2. Vérifier les logs du backend :
```bash
docker-compose logs backend | grep -i openai
```

## 🔄 Mode Développement

Pour le développement avec hot-reload, utilisez les volumes montés :

```yaml
# docker-compose.override.yml
version: '3.8'

services:
  backend:
    volumes:
      - ./backend:/app
    command: uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Puis :
```bash
docker-compose up
```

## 📊 Health Checks

Les deux services ont des health checks configurés :

- **Backend** : Vérifie GET / toutes les 30s
- **Frontend** : Vérifie la disponibilité du serveur toutes les 30s

Vérifier le statut :
```bash
docker-compose ps
```

## 🚀 Production

Pour la production, créez un `docker-compose.prod.yml` :

```yaml
version: '3.8'

services:
  backend:
    restart: always
    environment:
      - PYTHONUNBUFFERED=1
    # Pas de volumes montés

  frontend:
    restart: always
    # Build optimisé déjà configuré
```

Lancer en production :
```bash
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

## 📝 Notes

- **Multi-stage build** : Le frontend utilise un build multi-stage pour optimiser la taille de l'image
- **Health checks** : Les services attendent que le backend soit healthy avant de démarrer le frontend
- **Réseau** : Les services communiquent via un réseau Docker bridge dédié
- **Volumes** : Possibilité de monter les volumes pour le développement

## 🔒 Sécurité

Pour la production :

1. Ne pas exposer les ports directement, utiliser un reverse proxy (nginx)
2. Utiliser des secrets Docker pour les clés API
3. Limiter les ressources des conteneurs
4. Utiliser des images officielles et vérifiées
5. Scanner les images pour les vulnérabilités

```bash
# Scanner les images
docker scan deceptive-honeypot-backend
docker scan deceptive-honeypot-frontend
```

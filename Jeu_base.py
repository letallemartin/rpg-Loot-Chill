import pygame
import random
from Ennemie_base import Ennemie
from Hero_base import Hero
from projectile import Projectile

class Jeu:
	def __init__(self, tab, hero, hero_pos, tab_proj, vague = 0):
		self.tab = tab #list
		self.hero = hero #objet
		self.hero_pos = hero_pos #float
		self.tab_proj = tab_proj ##list
		self.vague = vague  #int

	def est_vie(self, perso):
		return perso.vie > 0

	def action_ennemi(self, ennemi):
		'''
		attaque de l'ennemi lorsqu'il est a proximité de joueur
		entré: self, ennemi
		action: si l'ennemi est a proximité ( inferieur à 150 pixel) du joueur attaque toute les 2 secondes sinon augmente la position x de l'ennemi
		'''
		if ennemi.pos[0] >= 150:
			ennemi.change_pos(ennemi.vitesse, 0)
		else:
			temp = pygame.time.get_ticks()
			if temp - ennemi.last_action >= 2000:
				self.hero.change_valeur("vie", -ennemi.attaque)
				ennemi.change_temps(temp)

	def spawn_ennemi(self):
		'''
		génére 4 ennemie si la liste d'ennemies est vide
		entré: self
		action: si la condition est valide recupére l'ennemie de type_ennemi() et l'ajoute à la liste d'ennemie (action répété 4 fois)
		'''
		if len(self.tab) == 0:
			self.vague += 1
			for i in range(4):
				x = random.randint(600, 700)
				y = random.randint(50, 350)
				ennemi = self.type_ennemi(x, y)
				self.tab.append(ennemi)

	def type_ennemi(self, x, y):
		'''
		génére un ennemie aléatoire avec un niveau de difficulté 
		entré: self, x, y
		action: Ennemie généré avec ces caractéristique
		'''
		luk = random.randint(1,100)
		if 60 <= luk <= 80 and self.hero.xp["niveau"] > 0:
			ennemi = Ennemie(55,7, 0, [x, y, 50, 50], 2, -0.25)
		elif luk > 80 and self.hero.xp["niveau"] > 2:
			ennemi = Ennemie(95,14, 0, [x, y, 50, 50], 3, -0.12)
		else:
			ennemi = Ennemie(30,4, 0, [x, y, 50, 50], 1, -0.35) 
		return ennemi

	def ennemie_proche(self):
		'''
		cible l'ennemi le plus proche
		entré: self
		action: on parcour la liste d'ennemi, l'ennemi le plus proche du joueur est pris pour cible
		'''
		cible = self.tab[0]
		for ennemie in self.tab[1:]:
			if ennemie.pos[0] < cible.pos[0]:
				cible = ennemie
		return cible

	def verif_pojectil(self):
			for projectiles in self.tab_proj:
				if self.action_projectile(projectiles):
						projectiles.ennemi_cible.change_valeur("vie", -self.hero.attaque)
						if not self.est_vie(projectiles.ennemi_cible):
							self.verif_ennemi(projectiles.ennemi_cible)
							self.tab.remove(projectiles.ennemi_cible)
			
	def attaque_hero(self):
		"""
		attaque l'ennemi le plus proche
		entré: self
		action: verifie si 1.5 secondes sont passer et qu'il reste des ennemi.
		si valide alors on recupere la position de l'ennemi le plus proche et lance un projectile
		"""
		temp = pygame.time.get_ticks()
		if temp - self.hero.last_action >= 1500 and len(self.tab) > 0:
			ennemi_cible = self.ennemie_proche()
			projectile = Projectile([self.hero_pos[0] + self.hero_pos[2], self.hero_pos[1] + 25], 10, ennemi_cible)
			self.tab_proj.append(projectile)
			self.hero.change_temps(temp)
		self.verif_pojectil()



	def action_projectile(self, projectiles):
		if len(self.tab_proj) > 0:
			projectiles.deplace_projectile()
			if projectiles.est_touché():
				self.tab_proj.remove(projectiles)
				return True

	def verif_ennemi(self, ennemi_cible):
		for i in range (1, 4):
			if ennemi_cible.level == i:
				self.hero.change_dico("actuelle", 5 * i)
				self.hero.change_valeur("argent", 5 * i)
		self.hero.verif_level()

	def change_prix(self,bouton):
		bouton["prix"] *= 1.35
		bouton["prix"] = round(bouton["prix"],2)

	def est_argent(self, bouton):
		if self.hero.argent >= bouton["prix"]:
			self.hero.change_valeur("argent", - bouton["prix"])
			return True
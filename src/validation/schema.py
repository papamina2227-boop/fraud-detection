import pandera as pa
from pandera import Column, Check


# ============================================================
# SCHEMA DE VALIDATION DES TRANSACTIONS BANCAIRES
# ============================================================

transaction_schema = pa.DataFrameSchema(

    columns={

        # Identifiant unique de chaque transaction
        "transaction_id": Column(
            str,
            nullable=False,
            unique=True
        ),

        # Date et heure de la transaction
        "timestamp": Column(
            str,
            nullable=False
        ),

        # Montant obligatoirement positif
        "amount": Column(
            float,
            Check.greater_than(0),
            nullable=False
        ),

        # Nom du commerçant
        "merchant": Column(
            str,
            nullable=False
        ),

        # Pays de la transaction
        "country": Column(
            str,
            nullable=False
        ),

        # Heure comprise entre 0 et 23
        "hour": Column(
            int,
            Check.in_range(0, 23),
            nullable=False
        ),

        # 0 = transaction normale, 1 = fraude
        "is_fraud": Column(
            int,
            Check.isin([0, 1]),
            nullable=False
        )
    },

    # Refuser les colonnes inattendues
    strict=True,

    # Refuser les lignes contenant des valeurs nulles
    coerce=True
)
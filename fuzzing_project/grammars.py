# BNF Grammar Rules for grammar fuzzing for the snack machine function
SNACK_GRAMMAR = {
    "<start>": ["<commands>"],
    "<commands>":[
        "BUY <item> <small_int>;",
        "REFUND <small_int>;",
        "COUPON <coupon>;",
        "ADMIN <admin_cmd>;",
    ],

    "<item>": ["CHIPS", "SODA", "CANDY"],

    "<coupon>": ["SAVE10", "SAVE50", "HELLO"],

    "<admin_cmd>": ["STATUS", "PING"],

    "<small_int>": list(map(str, range(1, 11))),
}
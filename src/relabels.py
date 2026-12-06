"""Proposed labels for the llama3.2 edits in test and dev (written by Claude, to be checked by a person).
Format: pair_id suffix -> (change_type, direction) ; 'DROP' removes a broken or contradictory edit."""
M, L, N = 'more_protective', 'less_protective', 'neutral_unclear'
NONE = ('none', N)
TEST = {
 '000': ('purpose', M), '004': ('recipient', M), '005': ('user_right', M), '006': ('purpose', M),
 '013': ('purpose', L), '018': ('data_collected', M), '019': ('notification', M), '020': ('user_right', N),
 '023': NONE, '026': NONE, '027': ('user_right', M), '028': NONE, '029': ('user_right', M),
 '033': ('notification', M), '035': NONE, '036': ('user_right', M), '037': ('notification', M),
 '039': ('purpose', L), '040': ('recipient', N), '044': ('purpose', L), '048': ('notification', M),
 '049': ('data_collected', M), '050': ('purpose', L), '053': ('recipient', N), '054': ('data_collected', M),
 '055': ('user_right', M), '056': ('data_collected', M), '057': ('purpose', L), '059': 'DROP',
 '061': ('recipient', L), '065': ('user_right', M), '068': ('data_collected', L), '069': ('recipient', M),
 '071': ('user_right', M), '074': ('user_right', M), '075': ('recipient', M), '077': ('purpose', M),
 '078': ('user_right', M), '079': ('recipient', M), '081': ('data_collected', M), '085': ('retention', M),
 '091': ('notification', M), '092': ('purpose', L), '099': 'DROP', '102': ('recipient', M),
 '104': ('recipient', M), '108': NONE, '114': ('recipient', M), '115': NONE, '121': ('purpose', L),
 '128': ('data_collected', M), '132': ('data_collected', M), '135': NONE, '137': ('user_right', M),
 '139': ('user_right', M), '144': NONE, '147': ('notification', M), '148': ('recipient', M), '149': NONE,
 '152': ('data_collected', L), '157': ('user_right', M), '159': 'DROP', '161': ('data_collected', N),
 '166': ('recipient', M), '171': NONE, '176': ('data_collected', M), '183': NONE, '185': ('purpose', L),
 '186': ('recipient', M), '187': ('recipient', L), '188': ('user_right', M), '189': ('data_collected', L),
 '190': NONE, '194': ('retention', M), '195': ('recipient', M), '197': 'DROP', '199': 'DROP',
}
DEV = {
 '000': ('purpose', M), '003': ('notification', M), '004': ('recipient', M), '006': NONE,
 '008': ('data_collected', M), '009': NONE, '012': ('notification', M), '015': ('purpose', L),
 '016': ('recipient', N), '017': ('data_collected', L), '018': ('purpose', L), '028': ('user_right', M),
 '032': ('notification', M), '034': ('user_right', M), '036': ('retention', M), '041': ('purpose', M),
 '042': NONE, '045': ('purpose', M), '048': ('notification', N), '050': ('purpose', M),
 '051': ('recipient', M), '052': NONE, '055': NONE, '057': ('data_collected', M), '058': ('notification', M),
 '059': ('purpose', N), '064': 'DROP', '065': ('user_right', M), '066': ('purpose', L), '068': NONE,
 '069': ('user_right', M), '073': ('data_collected', L), '074': ('notification', M), '075': NONE,
 '077': ('user_right', M), '079': 'DROP', '081': ('purpose', M), '083': ('user_right', M),
 '084': ('data_collected', L), '088': ('purpose', L), '089': ('recipient', N), '090': ('user_right', M),
 '092': ('data_collected', M), '095': NONE, '102': ('data_collected', M), '103': ('data_collected', M),
 '107': ('recipient', M), '109': ('data_collected', M), '110': ('purpose', M), '112': ('data_collected', L),
 '114': ('purpose', L), '116': ('data_collected', M), '118': NONE, '119': 'DROP', '120': ('purpose', M),
 '121': ('purpose', L), '122': ('recipient', N), '123': ('purpose', M), '124': 'DROP', '125': ('purpose', N),
 '126': ('user_right', M), '129': ('purpose', L), '132': NONE, '135': ('purpose', M), '137': ('recipient', M),
 '138': ('purpose', M), '140': ('data_collected', M), '141': ('retention', N), '145': ('recipient', M),
 '146': ('recipient', L), '148': ('purpose', L), '149': ('purpose', M),
}
RELABELS = {'test': TEST, 'dev': DEV}

# Curated new rule edits for test and dev: (policy_id, segment_id, rule name)
CURATED_RULES = {'test': None, 'dev': None}   # filled from the review list below by old_sentence prefix
CURATED_TEST_PREFIXES = [
 'We may collect different types of information about your location', 'We may disclose Personal Information to Parent Companies',
 'SHARING INFORMATION We may share personal information within', 'This means that, by default, they are not deleted',
 'We may collect information about you during your use of the Services', 'Submitting an Order When you submit an order',
 'We use information to respond to your requests', 'We may share aggregated demographic information (data that cannot',
 'We use this information to contact the user about services', 'Data Retention Upon your request, we will remove',
 'We also log, and retain indefinitely', 'We may occasionally share aggregated, anonymous information',
 'To communicate with you, to send you information about our products', 'We will use this information to complete the transaction',
 'As we stated earlier, we may also provide your physical mailing address', 'We will retain and use your information as necessary',
 'Registering your Caribou Gift Card', 'Except for the IP address you use to create the account',
 'We use information to look at site trends', 'As set forth in this Privacy Policy, we may share Information',
 'Aggregate Information (non-personally identifiable) We share aggregated', 'We may use this information to contact you about the content',
]
CURATED_DEV_PREFIXES = [
 'For example, when you place an item on layaway', 'Corporate Parents and Affiliates We may share your personal information',
 'Device informationsuch as your hardware model', 'We also may use this information to analyze site usage',
 'We may share information within our family of affiliated companies', 'If we learn that a child under the age of 13',
]

# Hand-written retention edits for test (policy_id, segment_id, old sentence, new sentence, direction)
HAND_EDITS_TEST = [
 (1259, 36, 'We store information you provide us on our secure servers.',
  'We store information you provide us on our secure servers and delete it 30 days after you close your account.', M),
 (1694, 15, 'Any personal information that we collect will be stored in secure servers hosted in the U.S. or Canada.',
  'Any personal information that we collect will be stored indefinitely in secure servers hosted in the U.S. or Canada.', L),
 (1539, 22, 'If we learn that personal information of someone less than 13-years-of-age has been collected through our services, then we will take the appropriate steps to delete this information.',
  'If we learn that personal information of someone less than 13-years-of-age has been collected through our services, then we may retain this information for our records.', L),
 (303, 31, 'However, the posts and content you made during your tenure as a reddit user will not be automatically deleted as part of the account removal process, though your username will be publicly disassociated with all posts.',
  'However, the posts and content you made during your tenure as a reddit user will be automatically deleted as part of the account removal process, and your username will be publicly disassociated with all posts.', M),
 (1498, 34, 'We also keep information to resolve disputes, enforce our agreements and as otherwise required by law.',
  'We also keep information indefinitely to resolve disputes, enforce our agreements and as otherwise required by law.', L),
 (1713, 72, "Certain Information collected for certain entries into Promotions are subject to corporate and regulatory recordkeeping requirements and will not be deleted upon the user's request, unless the entrant is a child under the age of 13 years old.",
  'Certain Information collected for certain entries into Promotions is deleted 90 days after the Promotion ends, unless corporate or regulatory recordkeeping requirements apply.', M),
 (1070, 4, 'We may collect and store your user ID associated with a SNS account that you use to sign in to your Tribune account or connect or use with the Services.',
  'We may collect and store your user ID associated with a SNS account that you use to sign in to your Tribune account or connect or use with the Services, and we delete it when you disconnect that account.', M),
]

import Contacts  # from pyobjc-framework-Contacts
import mac_imessage
from imessage_reader import fetch_data


class iMessage:
    def __init__(self, explicitUS=True):
        self.DB_PATH = "/Users/lucasfrias/Library/Messages/chat.db"
        self.fd = fetch_data.FetchData(self.DB_PATH)
        self.messages = self.fd.get_messages()
        self.contacts = []  # list of dictionaries with the number, and then the name as a key value pair
        ##get contacts once for reference later
        # (you know this is some magical apple system objective c shit with the
        # pascal casing and complicated name convention!!!)
        store = Contacts.CNContactStore.alloc().init()
        keys_to_fetch = [
            Contacts.CNContactPhoneNumbersKey,
            Contacts.CNContactGivenNameKey,
            Contacts.CNContactFamilyNameKey,
        ]
        fetch_request = Contacts.CNContactFetchRequest.alloc().initWithKeysToFetch_(
            keys_to_fetch
        )

        def handler(contact, stop_ptr):
            protoDict = {}
            number = "No"
            for phone in contact.phoneNumbers():
                number = (
                    phone.value()
                    .stringValue()
                    .replace("-", "")
                    .replace("(", "")
                    .replace(")", "")
                    .strip()
                    .replace(" ", "")
                )  # removes weird formatting in numbers
                # fix us number formatting if explicity set
                number = "+1" + number if number[:2] != "+1" and explicitUS else number

            protoDict[number] = contact.givenName() + " " + contact.familyName()
            self.contacts.append(protoDict)

        store.enumerateContactsWithFetchRequest_error_usingBlock_(
            fetch_request, None, handler
        )
        # turn list of dictionaries to big dictionary
        merged = {}
        for d in self.contacts:
            merged.update(d)
        self.contacts = merged

    def sendMessage(self, recipient, message):
        mac_imessage.send(message=message, phone_number=recipient, medium="iMessage")

    def generatorForSender(self, sender):
        """Returns a generator for messages from a specific sender."""
        for message in self.messages:
            if message[0] == sender:
                yield message  # return through a generator

    def getConversation(self, sender):
        """Returns a list of messages from a specific sender."""
        gen = self.generatorForSender(sender)  # generator from sender
        messages = []
        while True:
            try:
                value = next(gen)  # go through next value
                messages.append(value)  # return it
            except StopIteration:
                break  # generator is exhausted
        return messages

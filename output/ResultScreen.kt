```kotlin
import androidx.compose.foundation.Image
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.launch

data class User(val name: String, val login: String, val imageUrl: String)
data class Order(val id: Int, val title: String, val date: String)

sealed class UserEvent {
    data class NameChange(val name: String) : UserEvent()
    object SaveProfile : UserEvent()
}

data class UserState(val user: User, val orders: List<Order>, val isLoading: Boolean = false)

class UserViewModel : ViewModel() {
    private val _userState = MutableStateFlow(UserState(User("", "", ""), emptyList()))
    val userState: StateFlow<UserState> get() = _userState

    init {
        getUserProfile()
        getOrders()
    }

    private fun getUserProfile() {
        viewModelScope.launch {
            // Simulate network call
            val user = User("John Doe", "johndoe", "https://example.com/johndoe.jpg")
            _userState.update { it.copy(user = user, isLoading = false) }
        }
    }

    private fun getOrders() {
        viewModelScope.launch {
            // Simulate network call
            val orders = listOf(
                Order(1, "Order 1", "2023-04-01"),
                Order(2, "Order 2", "2023-04-02"),
                Order(3, "Order 3", "2023-04-03")
            )
            _userState.update { it.copy(orders = orders, isLoading = false) }
        }
    }

    fun onEvent(event: UserEvent) {
        when (event) {
            is UserEvent.NameChange -> {
                // Handle name change
            }
            UserEvent.SaveProfile -> {
                // Handle save profile
            }
        }
    }
}

@Composable
fun UserScreen(viewModel: UserViewModel) {
    val userState by viewModel.userState.collectAsState()

    Column(
        modifier = Modifier.padding(16.dp)
    ) {
        ProfileHeader(user = userState.user)
        OrderList(orders = userState.orders)
    }
}

@Composable
fun ProfileHeader(user: User) {
    Column(
        modifier = Modifier.padding(16.dp)
    ) {
        ProfileImage(imageUrl = user.imageUrl)
        ProfileInfo(name = user.name, login = user.login)
    }
}

@Composable
fun OrderList(orders: List<Order>) {
    LazyColumn(
        modifier = Modifier.padding(16.dp)
    ) {
        items(orders) { order ->
            OrderItem(order = order)
        }
    }
}

@Composable
fun ProfileImage(imageUrl: String) {
    Image(
        painter = painterResource(id = R.drawable.profile_image),
        contentDescription = "Profile Image",
        modifier = Modifier.size(100.dp).clip(CircleShape),
        contentScale = ContentScale.Crop
    )
}

@Composable
fun ProfileInfo(name: String, login: String) {
    Column(
        modifier = Modifier.padding(8.dp)
    ) {
        Text(
            text = name,
            fontSize = 24.sp,
            fontWeight = FontWeight.Bold
        )
        Text(
            text = login,
            fontSize = 16.sp,
            color = Color.Gray
        )
    }
}

@Composable
fun OrderItem(order: Order) {
    Row(
        modifier = Modifier.padding(8.dp)
    ) {
        Text(
            text = order.id.toString(),
            fontSize = 16.sp,
            fontWeight = FontWeight.Bold
        )
        Spacer(modifier = Modifier.width(16.dp))
        Text(
            text = order.title,
            fontSize = 16.sp
        )
        Spacer(modifier = Modifier.weight(1f))
        Text(
            text = order.date,
            fontSize = 16.sp,
            color = Color.Gray
        )
    }
}
```